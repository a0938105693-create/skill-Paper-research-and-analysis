"""JSON state storage for ResearchCritic."""

from __future__ import annotations

import json
from pathlib import Path

from .models import ProjectState

DEFAULT_STATE_DIR = ".researchcritic"
DEFAULT_STATE_FILE = "state.json"


def default_state_path(workspace: str | Path = ".") -> Path:
    return Path(workspace) / DEFAULT_STATE_DIR / DEFAULT_STATE_FILE


def load_state(path: str | Path) -> ProjectState:
    state_path = Path(path)
    if not state_path.exists():
        return ProjectState()
    with state_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"state file must contain a JSON object: {state_path}")
    return ProjectState.from_dict(data)


def save_state(state: ProjectState, path: str | Path) -> None:
    state_path = Path(path)
    state_path.parent.mkdir(parents=True, exist_ok=True)
    with state_path.open("w", encoding="utf-8") as handle:
        json.dump(state.to_dict(), handle, ensure_ascii=False, indent=2)
        handle.write("\n")

