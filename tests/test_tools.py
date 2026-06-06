from pathlib import Path

from researchcritic.tools import FileSafetyError, load_paper, safe_markdown_filename, save_markdown


def test_safe_markdown_filename():
    assert safe_markdown_filename("../Bad Report?.txt") == "Bad_Report_.txt.md"
    assert safe_markdown_filename("report") == "report.md"


def test_save_and_load_markdown(tmp_path: Path):
    saved = save_markdown("# Report\n", "../unsafe name.md", tmp_path)

    assert saved.parent == tmp_path
    assert saved.name == "unsafe_name.md"
    assert load_paper(saved.name, tmp_path) == "# Report\n"


def test_load_rejects_path_traversal(tmp_path: Path):
    outside = tmp_path.parent / "outside.md"
    outside.write_text("secret", encoding="utf-8")

    try:
        load_paper(outside, tmp_path)
    except FileSafetyError:
        pass
    else:
        raise AssertionError("path traversal should fail")
