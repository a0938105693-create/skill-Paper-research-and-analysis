"""Prompt loading and assembly."""

from __future__ import annotations

from pathlib import Path


PROMPT_FILENAMES = {
    "system": "system_prompt.zh.md",
    "single": "single_paper_template.zh.md",
    "survey": "literature_survey_template.zh.md",
}


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def prompt_dir(root: str | Path | None = None) -> Path:
    return (Path(root) if root else project_root()) / "prompts"


def read_prompt(name: str, root: str | Path | None = None) -> str:
    if name not in PROMPT_FILENAMES:
        allowed = ", ".join(sorted(PROMPT_FILENAMES))
        raise KeyError(f"unknown prompt name {name!r}; expected one of: {allowed}")
    path = prompt_dir(root) / PROMPT_FILENAMES[name]
    return path.read_text(encoding="utf-8")


def strip_outer_code_fence(markdown: str) -> str:
    lines = markdown.strip().splitlines()
    if len(lines) >= 3 and lines[0].startswith("# "):
        lines = lines[1:]
    while lines and not lines[0].strip():
        lines.pop(0)
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].startswith("```"):
        lines = lines[:-1]
    return "\n".join(lines).strip() + "\n"


def assembled_system_prompt(root: str | Path | None = None) -> str:
    system = strip_outer_code_fence(read_prompt("system", root))
    single = strip_outer_code_fence(read_prompt("single", root))
    survey = strip_outer_code_fence(read_prompt("survey", root))
    return (
        system
        + "\n\n## 附录 A：单篇论文批判性分析模板\n\n"
        + single
        + "\n\n## 附录 B：领域调研综述报告模板\n\n"
        + survey
    )

