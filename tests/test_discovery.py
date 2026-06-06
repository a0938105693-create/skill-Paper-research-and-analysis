from datetime import datetime, timezone
import json
from pathlib import Path

from researchcritic.discovery import default_since_year, flatten_top_venues, load_discovery_record, safe_slug


def test_default_since_year():
    assert default_since_year(datetime(2026, 6, 6, tzinfo=timezone.utc)) == 2024


def test_flatten_top_venues():
    venues = flatten_top_venues("ai_ml,nlp")

    assert "ICLR" in venues
    assert "ACL" in venues


def test_safe_slug():
    assert safe_slug("A Paper: With / Symbols!") == "a_paper_with_symbols"


def test_load_discovery_record(tmp_path: Path):
    (tmp_path / "texts").mkdir()
    (tmp_path / "digests").mkdir()
    (tmp_path / "texts" / "paper.txt").write_text("full text", encoding="utf-8")
    (tmp_path / "digests" / "paper_digest.md").write_text("digest", encoding="utf-8")
    (tmp_path / "metadata.json").write_text(
        json.dumps(
            {
                "papers": [
                    {
                        "title": "Paper",
                        "local_text": "texts/paper.txt",
                        "local_digest": "digests/paper_digest.md",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    record, text_path, digest_path = load_discovery_record(tmp_path, 1)

    assert record["title"] == "Paper"
    assert text_path.name == "paper.txt"
    assert digest_path is not None
    assert digest_path.name == "paper_digest.md"
