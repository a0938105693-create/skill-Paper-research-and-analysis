"""State models for ResearchCritic."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@dataclass(slots=True)
class ResearchFrame:
    domain: str
    core_scientific_question: str
    scenario_characteristics: str
    user_goal: str
    constraints_or_preferences: str = ""
    established_or_updated_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ResearchFrame":
        return cls(
            domain=str(data.get("domain", "")),
            core_scientific_question=str(data.get("core_scientific_question", "")),
            scenario_characteristics=str(data.get("scenario_characteristics", "")),
            user_goal=str(data.get("user_goal", "")),
            constraints_or_preferences=str(data.get("constraints_or_preferences", "")),
            established_or_updated_at=str(
                data.get("established_or_updated_at") or data.get("updated_at") or utc_now_iso()
            ),
        )


@dataclass(slots=True)
class PaperMemory:
    paper_id: str
    title: str
    venue_year: str = "not provided"
    domain_or_task: str = ""
    problem: str = ""
    core_method: str = ""
    claimed_contribution: str = ""
    key_evidence: str = ""
    main_strengths: str = ""
    main_weaknesses: str = ""
    unresolved_questions: str = ""
    relevance_to_research_frame: str = ""
    confidence: str = "medium"
    created_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PaperMemory":
        return cls(
            paper_id=str(data.get("paper_id", "")),
            title=str(data.get("title", "")),
            venue_year=str(data.get("venue_year", "not provided")),
            domain_or_task=str(data.get("domain_or_task", "")),
            problem=str(data.get("problem", "")),
            core_method=str(data.get("core_method", "")),
            claimed_contribution=str(data.get("claimed_contribution", "")),
            key_evidence=str(data.get("key_evidence", "")),
            main_strengths=str(data.get("main_strengths", "")),
            main_weaknesses=str(data.get("main_weaknesses", "")),
            unresolved_questions=str(data.get("unresolved_questions", "")),
            relevance_to_research_frame=str(data.get("relevance_to_research_frame", "")),
            confidence=str(data.get("confidence", "medium")),
            created_at=str(data.get("created_at") or utc_now_iso()),
        )


@dataclass(slots=True)
class AnalysisFile:
    filename: str
    report_type: str
    related_paper_id: str = ""
    created_at: str = field(default_factory=utc_now_iso)
    short_summary: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AnalysisFile":
        return cls(
            filename=str(data.get("filename", "")),
            report_type=str(data.get("report_type", "")),
            related_paper_id=str(data.get("related_paper_id", "")),
            created_at=str(data.get("created_at") or utc_now_iso()),
            short_summary=str(data.get("short_summary", "")),
        )


@dataclass(slots=True)
class ProjectState:
    research_frame: ResearchFrame | None = None
    papers: list[PaperMemory] = field(default_factory=list)
    analysis_files: list[AnalysisFile] = field(default_factory=list)
    version: str = "1"

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "research_frame": self.research_frame.to_dict() if self.research_frame else None,
            "papers": [paper.to_dict() for paper in self.papers],
            "analysis_files": [item.to_dict() for item in self.analysis_files],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ProjectState":
        frame_data = data.get("research_frame")
        return cls(
            version=str(data.get("version", "1")),
            research_frame=ResearchFrame.from_dict(frame_data) if frame_data else None,
            papers=[PaperMemory.from_dict(item) for item in data.get("papers", [])],
            analysis_files=[
                AnalysisFile.from_dict(item) for item in data.get("analysis_files", [])
            ],
        )

    def next_paper_id(self) -> str:
        return f"P{len(self.papers) + 1:02d}"

    def add_paper(self, paper: PaperMemory) -> None:
        existing = {item.paper_id for item in self.papers}
        if paper.paper_id in existing:
            raise ValueError(f"paper_id already exists: {paper.paper_id}")
        self.papers.append(paper)

