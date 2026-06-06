"""Small arXiv API client for metadata-based literature discovery."""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import quote_plus
from urllib.error import URLError
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

ARXIV_API = "https://export.arxiv.org/api/query"
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom"}


@dataclass(slots=True)
class ArxivPaper:
    title: str
    authors: list[str]
    summary: str
    published: str
    updated: str
    arxiv_id: str
    url: str
    categories: list[str]

    def to_markdown(self) -> str:
        authors = ", ".join(self.authors[:8])
        if len(self.authors) > 8:
            authors += ", et al."
        categories = ", ".join(self.categories)
        return (
            f"Title: {self.title}\n"
            f"Authors: {authors}\n"
            f"Published: {self.published}\n"
            f"Updated: {self.updated}\n"
            f"arXiv: {self.arxiv_id}\n"
            f"URL: {self.url}\n"
            f"Categories: {categories}\n\n"
            f"Abstract:\n{self.summary}\n"
        )


def search_arxiv(
    query: str,
    *,
    max_results: int = 5,
    sort_by: str = "relevance",
    timeout: int = 60,
) -> list[ArxivPaper]:
    if max_results < 1 or max_results > 50:
        raise ValueError("max_results must be between 1 and 50")
    params = (
        f"search_query=all:{quote_plus(query)}"
        f"&start=0&max_results={max_results}&sortBy={quote_plus(sort_by)}"
        "&sortOrder=descending"
    )
    url = f"{ARXIV_API}?{params}"
    request = Request(url, headers={"User-Agent": "ResearchCritic/0.1"})
    try:
        with urlopen(request, timeout=timeout) as response:
            xml_text = response.read()
    except URLError as exc:
        raise RuntimeError(f"arXiv API request failed for query {query!r}: {exc}") from exc
    root = ET.fromstring(xml_text)
    papers: list[ArxivPaper] = []
    for entry in root.findall("atom:entry", ATOM_NS):
        title = _clean_text(entry.findtext("atom:title", default="", namespaces=ATOM_NS))
        summary = _clean_text(entry.findtext("atom:summary", default="", namespaces=ATOM_NS))
        published = entry.findtext("atom:published", default="", namespaces=ATOM_NS)
        updated = entry.findtext("atom:updated", default="", namespaces=ATOM_NS)
        id_url = entry.findtext("atom:id", default="", namespaces=ATOM_NS)
        arxiv_id = id_url.rsplit("/", 1)[-1] if id_url else ""
        authors = [
            _clean_text(author.findtext("atom:name", default="", namespaces=ATOM_NS))
            for author in entry.findall("atom:author", ATOM_NS)
        ]
        categories = [
            item.attrib.get("term", "")
            for item in entry.findall("atom:category", ATOM_NS)
            if item.attrib.get("term")
        ]
        papers.append(
            ArxivPaper(
                title=title,
                authors=[author for author in authors if author],
                summary=summary,
                published=published,
                updated=updated,
                arxiv_id=arxiv_id,
                url=id_url,
                categories=categories,
            )
        )
    return papers


def _clean_text(value: str) -> str:
    return " ".join(value.split())
