from pathlib import Path

from researchcritic.agent import ResearchCriticAgent
from researchcritic.sectioned import (
    SINGLE_PAPER_SECTIONS,
    _extract_metadata_title,
    build_section_messages,
)


def test_sectioned_request_mentions_only_current_heading(tmp_path: Path):
    agent = ResearchCriticAgent(workspace=tmp_path)
    agent.set_research_frame(
        domain="LLM agents",
        core_scientific_question="How do agents improve safely?",
        scenario_characteristics="abstract-only triage",
        user_goal="critical review",
    )

    messages = build_section_messages(
        agent=agent,
        paper_text="Title: Example\nAbstract: Example abstract.",
        section=SINGLE_PAPER_SECTIONS[4],
        prior_context="### 0. 分析上下文与证据覆盖度\nlow evidence",
        paper_id="P01",
        report_title="Example",
        paper_digest="# Paper Digest\n\nEvidence",
        paper_metadata='{"venue": "arXiv"}',
    )

    user_text = messages[1]["content"]
    assert "当前章节：" in user_text
    assert "### 4. 关键实验与数据证据审查" in user_text
    assert "只写当前章节" in user_text
    assert "P01" in user_text
    assert "Evidence" in user_text
    assert "arXiv" in user_text


def test_extract_metadata_title():
    title = _extract_metadata_title('{"title": "Full Text Paper"}')

    assert title == "Full Text Paper"
