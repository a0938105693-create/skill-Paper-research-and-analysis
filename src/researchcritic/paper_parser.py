"""Lightweight paper text section parser.

This parser handles extracted PDF text, Markdown, and simple LaTeX sources.
It is intentionally dependency-free and conservative: it finds likely section
boundaries and produces evidence cards without pretending to understand tables.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import re


SECTION_ALIASES = {
    "abstract": ("abstract", "摘要"),
    "introduction": ("introduction", "intro", "引言"),
    "related_work": ("related work", "background", "相关工作"),
    "method": ("method", "methods", "methodology", "approach", "model", "方法"),
    "experiments": ("experiment", "experiments", "evaluation", "results", "实验", "结果"),
    "discussion": ("discussion", "analysis", "讨论", "分析"),
    "limitations": ("limitation", "limitations", "局限"),
    "conclusion": ("conclusion", "conclusions", "结论"),
    "references": ("references", "bibliography", "参考文献"),
}


@dataclass(slots=True)
class PaperSection:
    key: str
    heading: str
    text: str
    start_line: int
    end_line: int

    def to_dict(self) -> dict:
        data = asdict(self)
        data["char_count"] = len(self.text)
        data["word_estimate"] = len(self.text.split())
        return data


@dataclass(slots=True)
class EvidenceCard:
    section_key: str
    heading: str
    evidence_type: str
    content: str
    start_line: int

    def to_dict(self) -> dict:
        return asdict(self)


def parse_paper_text(text: str) -> list[PaperSection]:
    lines = text.splitlines()
    boundaries = _find_boundaries(lines)
    if not boundaries:
        return [PaperSection("full_text", "Full Text", text.strip(), 1, len(lines))]

    sections: list[PaperSection] = []
    for index, (line_no, heading) in enumerate(boundaries):
        start = line_no + 1
        end = boundaries[index + 1][0] if index + 1 < len(boundaries) else len(lines)
        body = "\n".join(lines[start:end]).strip()
        if not body:
            continue
        sections.append(
            PaperSection(
                key=classify_heading(heading),
                heading=heading.strip(),
                text=body,
                start_line=start + 1,
                end_line=end,
            )
        )
    return sections


def parse_paper_file(path: str | Path) -> list[PaperSection]:
    return parse_paper_text(Path(path).read_text(encoding="utf-8"))


def build_evidence_cards(sections: list[PaperSection], *, max_cards_per_section: int = 6) -> list[EvidenceCard]:
    cards: list[EvidenceCard] = []
    for section in sections:
        candidates = _candidate_sentences(section.text)
        for sentence, offset in candidates[:max_cards_per_section]:
            cards.append(
                EvidenceCard(
                    section_key=section.key,
                    heading=section.heading,
                    evidence_type=_classify_sentence(sentence, section.key),
                    content=sentence,
                    start_line=section.start_line + offset,
                )
            )
    return cards


def digest_markdown(sections: list[PaperSection], cards: list[EvidenceCard]) -> str:
    lines = ["# Paper Digest", ""]
    lines.append("## Section Map")
    lines.append("")
    lines.append("| Key | Heading | Lines | Characters |")
    lines.append("|---|---|---:|---:|")
    for section in sections:
        lines.append(
            f"| {section.key} | {section.heading} | "
            f"{section.start_line}-{section.end_line} | {len(section.text)} |"
        )
    lines.append("")
    lines.append("## Evidence Cards")
    lines.append("")
    for card in cards:
        lines.append(f"### {card.section_key}: {card.evidence_type}")
        lines.append("")
        lines.append(f"- Heading: {card.heading}")
        lines.append(f"- Line: {card.start_line}")
        lines.append(f"- Content: {card.content}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def classify_heading(heading: str) -> str:
    normalized = _normalize(heading)
    for key, aliases in SECTION_ALIASES.items():
        if any(alias in normalized for alias in aliases):
            return key
    return "other"


def _find_boundaries(lines: list[str]) -> list[tuple[int, str]]:
    boundaries: list[tuple[int, str]] = []
    for idx, raw in enumerate(lines):
        line = raw.strip()
        if not line:
            continue
        heading = _extract_heading(line)
        if heading:
            boundaries.append((idx, heading))
    return boundaries


def _extract_heading(line: str) -> str:
    latex = re.match(r"^\\(?:section|subsection|subsubsection)\*?\{(.+?)\}", line)
    if latex:
        return latex.group(1)
    markdown = re.match(r"^#{1,4}\s+(.+?)\s*$", line)
    if markdown:
        return markdown.group(1)
    numbered = re.match(r"^(?:\d+|[IVX]+)\.?\s+([A-Z][A-Za-z][A-Za-z\s/&-]{2,80})$", line)
    if numbered:
        return numbered.group(1)
    plain = _normalize(line)
    if any(any(alias == plain for alias in aliases) for aliases in SECTION_ALIASES.values()):
        return line
    return ""


def _candidate_sentences(text: str) -> list[tuple[str, int]]:
    cards: list[tuple[str, int]] = []
    for offset, paragraph in enumerate(text.splitlines()):
        paragraph = " ".join(paragraph.split())
        if len(paragraph) < 60:
            continue
        if _looks_evidence_rich(paragraph):
            cards.append((paragraph[:700], offset))
    if cards:
        return cards
    for offset, paragraph in enumerate(text.splitlines()):
        paragraph = " ".join(paragraph.split())
        if len(paragraph) >= 100:
            cards.append((paragraph[:700], offset))
    return cards


def _looks_evidence_rich(sentence: str) -> bool:
    lowered = sentence.lower()
    evidence_markers = (
        "we propose",
        "we evaluate",
        "we compare",
        "we show",
        "results",
        "baseline",
        "ablation",
        "outperform",
        "accuracy",
        "f1",
        "error",
        "significant",
        "dataset",
        "human",
        "experiment",
        "table",
        "figure",
        "%",
    )
    return any(marker in lowered for marker in evidence_markers) or bool(re.search(r"\d", sentence))


def _classify_sentence(sentence: str, section_key: str) -> str:
    lowered = sentence.lower()
    if "ablation" in lowered:
        return "ablation"
    if any(word in lowered for word in ("baseline", "compare", "outperform", "sota")):
        return "baseline_or_result"
    if any(word in lowered for word in ("dataset", "benchmark", "human", "participants")):
        return "data_or_task"
    if any(word in lowered for word in ("limitation", "future work", "fail")):
        return "limitation_or_failure"
    if section_key == "method":
        return "method_claim"
    if section_key == "experiments":
        return "experimental_result"
    return "claim_or_context"


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower().strip(":：."))

