"""ResearchCritic toolkit."""

from .agent import ResearchCriticAgent
from .models import PaperMemory, ProjectState, ResearchFrame

__all__ = [
    "PaperMemory",
    "ProjectState",
    "ResearchCriticAgent",
    "ResearchFrame",
]

__version__ = "0.1.0"

