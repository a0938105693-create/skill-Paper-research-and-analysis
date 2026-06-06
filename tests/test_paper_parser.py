from pathlib import Path

from researchcritic.paper_parser import build_evidence_cards, classify_heading, parse_paper_text


def test_classify_heading():
    assert classify_heading("Experiments") == "experiments"
    assert classify_heading("Related Work") == "related_work"
    assert classify_heading("Limitations") == "limitations"


def test_parse_markdown_sections_and_cards(tmp_path: Path):
    text = """# Title

## Abstract
We propose a method and evaluate it on 3 datasets, outperforming a baseline by 4%.

## Methods
We introduce a memory module that stores evidence-rich reflections.

## Experiments
The ablation study removes memory and accuracy drops from 82% to 74%.
"""
    sections = parse_paper_text(text)
    cards = build_evidence_cards(sections)

    assert [section.key for section in sections] == ["abstract", "method", "experiments"]
    assert any(card.evidence_type == "ablation" for card in cards)

