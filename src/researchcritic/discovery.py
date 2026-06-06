"""Multi-source paper discovery and safe open-access downloads."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import shutil
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .arxiv_client import search_arxiv
from .paper_parser import build_evidence_cards, digest_markdown, parse_paper_file

SEMANTIC_SCHOLAR_SEARCH = "https://api.semanticscholar.org/graph/v1/paper/search"

TOP_CS_VENUES = {
    "ai_ml": [
        "NeurIPS",
        "ICLR",
        "ICML",
        "AAAI",
        "IJCAI",
        "JMLR",
        "TMLR",
        "UAI",
        "AISTATS",
    ],
    "nlp": [
        "ACL",
        "EMNLP",
        "NAACL",
        "COLING",
        "TACL",
        "Findings of ACL",
    ],
    "cv": [
        "CVPR",
        "ICCV",
        "ECCV",
        "WACV",
        "TPAMI",
    ],
    "data_ir": [
        "SIGKDD",
        "KDD",
        "SIGIR",
        "WWW",
        "The Web Conference",
        "WSDM",
        "ICDE",
        "SIGMOD",
        "VLDB",
        "PVLDB",
    ],
    "systems": [
        "OSDI",
        "SOSP",
        "NSDI",
        "USENIX ATC",
        "EuroSys",
        "ASPLOS",
        "ISCA",
        "MICRO",
        "HPCA",
        "SIGCOMM",
    ],
    "security": [
        "USENIX Security",
        "IEEE Symposium on Security and Privacy",
        "CCS",
        "NDSS",
        "ACSAC",
    ],
    "pl_se": [
        "PLDI",
        "POPL",
        "OOPSLA",
        "ICSE",
        "FSE",
        "ASE",
        "ISSTA",
    ],
    "hci_graphics": [
        "CHI",
        "UIST",
        "CSCW",
        "SIGGRAPH",
        "SIGGRAPH Asia",
    ],
}


@dataclass(slots=True)
class DiscoveredPaper:
    title: str
    authors: list[str]
    year: int | None
    venue: str
    source: str
    abstract: str
    url: str
    pdf_url: str
    paper_id: str
    citation_count: int | None = None
    is_open_access: bool = False
    local_pdf: str = ""
    local_text: str = ""
    local_digest: str = ""
    local_abstract: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    def to_markdown(self) -> str:
        authors = ", ".join(self.authors[:10])
        if len(self.authors) > 10:
            authors += ", et al."
        return (
            f"Title: {self.title}\n"
            f"Authors: {authors}\n"
            f"Year: {self.year or 'not provided'}\n"
            f"Venue: {self.venue or 'not provided'}\n"
            f"Source: {self.source}\n"
            f"Paper ID: {self.paper_id}\n"
            f"URL: {self.url}\n"
            f"PDF: {self.pdf_url or 'not available'}\n"
            f"Citations: {self.citation_count if self.citation_count is not None else 'not provided'}\n"
            f"Open access: {self.is_open_access}\n\n"
            f"Abstract:\n{self.abstract}\n"
        )


def default_since_year(now: datetime | None = None) -> int:
    current = now or datetime.now(timezone.utc)
    return current.year - 2


def flatten_top_venues(profiles: str = "all") -> list[str]:
    if profiles == "all":
        values: list[str] = []
        for venues in TOP_CS_VENUES.values():
            values.extend(venues)
        return sorted(set(values))
    values = []
    for profile in profiles.split(","):
        key = profile.strip()
        if key:
            values.extend(TOP_CS_VENUES.get(key, [key]))
    return sorted(set(values))


def discover_papers(
    query: str,
    *,
    out_dir: str | Path,
    since_year: int | None = None,
    max_results: int = 30,
    sources: str = "arxiv,semantic_scholar",
    venue_profiles: str = "all",
    download_pdfs: bool = True,
    timeout: int = 90,
) -> list[DiscoveredPaper]:
    since_year = since_year or default_since_year()
    output = Path(out_dir)
    output.mkdir(parents=True, exist_ok=True)
    (output / "pdfs").mkdir(exist_ok=True)
    (output / "texts").mkdir(exist_ok=True)
    (output / "digests").mkdir(exist_ok=True)
    (output / "abstracts").mkdir(exist_ok=True)

    papers: list[DiscoveredPaper] = []
    source_errors: list[dict[str, str]] = []
    source_set = {item.strip() for item in sources.split(",") if item.strip()}
    if "arxiv" in source_set:
        try:
            papers.extend(_discover_arxiv(query, since_year=since_year, max_results=max_results, timeout=timeout))
        except RuntimeError as exc:
            source_errors.append({"source": "arxiv", "error": str(exc)})
    if "semantic_scholar" in source_set:
        try:
            papers.extend(
                _discover_semantic_scholar(
                    query,
                    since_year=since_year,
                    max_results=max_results,
                    venues=flatten_top_venues(venue_profiles),
                    timeout=timeout,
                )
            )
        except RuntimeError as exc:
            source_errors.append({"source": "semantic_scholar", "error": str(exc)})

    papers = _dedupe_papers(papers)[:max_results]
    for index, paper in enumerate(papers, start=1):
        stem = f"{index:03d}_{safe_slug(paper.title)}"
        abstract_path = output / "abstracts" / f"{stem}.md"
        abstract_path.write_text(paper.to_markdown(), encoding="utf-8")
        paper.local_abstract = str(abstract_path.relative_to(output))
        if download_pdfs and paper.pdf_url:
            pdf_path = output / "pdfs" / f"{stem}.pdf"
            if _download_pdf(paper.pdf_url, pdf_path, timeout=timeout):
                paper.local_pdf = str(pdf_path.relative_to(output))
                text_path = output / "texts" / f"{stem}.txt"
                if extract_pdf_text(pdf_path, text_path):
                    paper.local_text = str(text_path.relative_to(output))
                    digest_path = output / "digests" / f"{stem}_digest.md"
                    sections = parse_paper_file(text_path)
                    cards = build_evidence_cards(sections)
                    digest_path.write_text(digest_markdown(sections, cards), encoding="utf-8")
                    paper.local_digest = str(digest_path.relative_to(output))

    metadata = {
        "query": query,
        "since_year": since_year,
        "sources": sorted(source_set),
        "venue_profiles": venue_profiles,
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "source_errors": source_errors,
        "papers": [paper.to_dict() for paper in papers],
    }
    (output / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (output / "index.md").write_text(_index_markdown(metadata), encoding="utf-8")
    return papers


def load_discovery_record(discovery_dir: str | Path, paper_index: int) -> tuple[dict, Path, Path | None]:
    folder = Path(discovery_dir).expanduser().resolve()
    metadata_path = folder / "metadata.json"
    data = json.loads(metadata_path.read_text(encoding="utf-8"))
    papers = data.get("papers", [])
    if paper_index < 1 or paper_index > len(papers):
        raise IndexError(f"paper_index must be between 1 and {len(papers)}")
    record = papers[paper_index - 1]
    text_rel = record.get("local_text")
    if not text_rel:
        raise FileNotFoundError("selected paper has no extracted full text; run discovery with PDF download and pdftotext")
    text_path = folder / text_rel
    digest_path = folder / record["local_digest"] if record.get("local_digest") else None
    return record, text_path, digest_path


def _discover_arxiv(query: str, *, since_year: int, max_results: int, timeout: int) -> list[DiscoveredPaper]:
    papers = []
    for item in search_arxiv(query, max_results=min(max_results, 50), timeout=timeout):
        year = _year_from_date(item.published)
        if year is not None and year < since_year:
            continue
        arxiv_base = item.arxiv_id.split("v", 1)[0]
        papers.append(
            DiscoveredPaper(
                title=item.title,
                authors=item.authors,
                year=year,
                venue="arXiv",
                source="arxiv",
                abstract=item.summary,
                url=item.url,
                pdf_url=f"https://arxiv.org/pdf/{arxiv_base}",
                paper_id=item.arxiv_id,
                is_open_access=True,
            )
        )
    return papers


def _discover_semantic_scholar(
    query: str,
    *,
    since_year: int,
    max_results: int,
    venues: list[str],
    timeout: int,
) -> list[DiscoveredPaper]:
    fields = ",".join(
        [
            "title",
            "authors",
            "year",
            "venue",
            "abstract",
            "url",
            "openAccessPdf",
            "isOpenAccess",
            "citationCount",
            "externalIds",
        ]
    )
    params = {
        "query": query,
        "limit": str(min(max_results, 100)),
        "fields": fields,
        "year": f"{since_year}-",
    }
    url = f"{SEMANTIC_SCHOLAR_SEARCH}?{urlencode(params)}"
    headers = {"User-Agent": "ResearchCritic/0.1"}
    api_key = os.environ.get("SEMANTIC_SCHOLAR_API_KEY") or os.environ.get("S2_API_KEY")
    if api_key:
        headers["x-api-key"] = api_key
    request = Request(url, headers=headers)
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError) as exc:
        raise RuntimeError(f"Semantic Scholar request failed for query {query!r}: {exc}") from exc

    papers = []
    venue_set = {_normalize_venue(venue) for venue in venues}
    for item in payload.get("data", []):
        venue = str(item.get("venue") or "")
        if venue_set and not _venue_matches(venue, venue_set):
            continue
        pdf = item.get("openAccessPdf") or {}
        pdf_url = str(pdf.get("url") or "")
        authors = [str(author.get("name", "")) for author in item.get("authors", []) if author.get("name")]
        papers.append(
            DiscoveredPaper(
                title=str(item.get("title") or ""),
                authors=authors,
                year=item.get("year"),
                venue=venue,
                source="semantic_scholar",
                abstract=str(item.get("abstract") or ""),
                url=str(item.get("url") or ""),
                pdf_url=pdf_url,
                paper_id=str(item.get("paperId") or ""),
                citation_count=item.get("citationCount"),
                is_open_access=bool(item.get("isOpenAccess") or pdf_url),
            )
        )
    return papers


def _download_pdf(url: str, path: Path, *, timeout: int) -> bool:
    request = Request(url, headers={"User-Agent": "ResearchCritic/0.1"})
    try:
        with urlopen(request, timeout=timeout) as response:
            data = response.read()
    except (HTTPError, URLError, TimeoutError):
        return False
    if not data.startswith(b"%PDF") and b"application/pdf" not in str(response.headers).lower().encode():
        return False
    path.write_bytes(data)
    return True


def _dedupe_papers(papers: list[DiscoveredPaper]) -> list[DiscoveredPaper]:
    seen = set()
    deduped = []
    for paper in papers:
        key = _normalize_title(paper.title)
        if not key or key in seen:
            continue
        seen.add(key)
        deduped.append(paper)
    return deduped


def _index_markdown(metadata: dict) -> str:
    lines = [
        "# ResearchCritic Paper Discovery Index",
        "",
        f"- Query: {metadata['query']}",
        f"- Since year: {metadata['since_year']}",
        f"- Sources: {', '.join(metadata['sources'])}",
        f"- Generated at: {metadata['generated_at']}",
        "",
    ]
    if metadata.get("source_errors"):
        lines.extend(["## Source Errors", ""])
        for item in metadata["source_errors"]:
            lines.append(f"- {item['source']}: {item['error']}")
        lines.append("")
    lines.extend(
        [
            "## Papers",
            "",
        "| # | Title | Year | Venue | Source | PDF | Text | Digest | Abstract |",
        "|---:|---|---:|---|---|---|---|---|---|",
        ]
    )
    for index, paper in enumerate(metadata["papers"], start=1):
        pdf = paper.get("local_pdf") or paper.get("pdf_url") or ""
        abstract = paper.get("local_abstract") or ""
        text = paper.get("local_text") or ""
        digest = paper.get("local_digest") or ""
        lines.append(
            f"| {index} | {paper['title']} | {paper.get('year') or ''} | "
            f"{paper.get('venue') or ''} | {paper.get('source') or ''} | "
            f"{pdf} | {text} | {digest} | {abstract} |"
        )
    return "\n".join(lines).rstrip() + "\n"


def safe_slug(title: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", title.lower()).strip("_")
    return slug[:90] or "paper"


def extract_pdf_text(pdf_path: str | Path, text_path: str | Path) -> bool:
    binary = shutil.which("pdftotext")
    if not binary:
        return False
    pdf = Path(pdf_path)
    out = Path(text_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        subprocess.run(
            [binary, "-layout", str(pdf), str(out)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=120,
        )
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return False
    return out.exists() and out.stat().st_size > 0


def _year_from_date(value: str) -> int | None:
    if not value:
        return None
    try:
        return int(value[:4])
    except ValueError:
        return None


def _normalize_title(title: str) -> str:
    return re.sub(r"\W+", "", title).lower()


def _normalize_venue(venue: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", venue.lower())


def _venue_matches(venue: str, venue_set: set[str]) -> bool:
    normalized = _normalize_venue(venue)
    if not normalized:
        return False
    return any(item in normalized or normalized in item for item in venue_set)
