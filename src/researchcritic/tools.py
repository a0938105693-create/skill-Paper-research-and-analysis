"""Safe local file tools for trusted ResearchCritic deployments."""

from __future__ import annotations

from pathlib import Path

MAX_PAPER_BYTES = 5 * 1024 * 1024


class FileSafetyError(ValueError):
    """Raised when a requested path is outside the allowed workspace."""


def resolve_inside(base_dir: str | Path, target: str | Path) -> Path:
    base = Path(base_dir).expanduser().resolve()
    path = Path(target).expanduser()
    if not path.is_absolute():
        path = base / path
    resolved = path.resolve()
    try:
        resolved.relative_to(base)
    except ValueError as exc:
        raise FileSafetyError(f"path is outside allowed directory: {target}") from exc
    return resolved


def safe_markdown_filename(filename: str) -> str:
    candidate = filename.strip().replace("\\", "/").split("/")[-1]
    allowed = []
    for char in candidate:
        if char.isalnum() or char in {"-", "_", "."}:
            allowed.append(char)
        else:
            allowed.append("_")
    safe = "".join(allowed).strip("._")
    if not safe:
        safe = "researchcritic_report"
    if not safe.endswith(".md"):
        safe += ".md"
    return safe[:160]


def save_markdown(
    content: str,
    filename: str,
    directory: str | Path,
    *,
    overwrite: bool = False,
) -> Path:
    safe_name = safe_markdown_filename(filename)
    target = resolve_inside(directory, safe_name)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and not overwrite:
        raise FileExistsError(f"file already exists: {target}")
    target.write_text(content, encoding="utf-8")
    return target


def load_paper(file_path: str | Path, base_dir: str | Path, *, max_bytes: int = MAX_PAPER_BYTES) -> str:
    path = resolve_inside(base_dir, file_path)
    if not path.exists():
        raise FileNotFoundError(path)
    if not path.is_file():
        raise IsADirectoryError(path)
    size = path.stat().st_size
    if size > max_bytes:
        raise ValueError(f"paper text file is too large: {size} bytes > {max_bytes} bytes")
    return path.read_text(encoding="utf-8")


def list_analysis_files(directory: str | Path, base_dir: str | Path) -> list[Path]:
    folder = resolve_inside(base_dir, directory)
    if not folder.exists():
        return []
    if not folder.is_dir():
        raise NotADirectoryError(folder)
    return sorted(path for path in folder.glob("*.md") if path.is_file())

