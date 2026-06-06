"""Simple deterministic routing helpers."""

from __future__ import annotations

from enum import Enum


class TaskType(str, Enum):
    BACKGROUND = "background"
    SINGLE_PAPER = "single_paper"
    SURVEY = "survey"
    SAVE = "save"
    UNKNOWN = "unknown"


SURVEY_TRIGGERS = (
    "生成领域综述",
    "写文献综述",
    "整理研究现状",
    "写相关工作",
    "survey",
    "literature review",
)

SINGLE_PAPER_TRIGGERS = (
    "分析这篇论文",
    "评价此文章",
    "批判性分析",
    "审稿式分析",
    "review this paper",
    "Title:",
    "Abstract:",
)

BACKGROUND_TRIGGERS = (
    "研究领域",
    "核心科学问题",
    "场景特点",
    "分析目标",
)

SAVE_TRIGGERS = (
    "保存",
    "save",
    "导出",
)


def route_user_text(text: str) -> TaskType:
    lowered = text.lower()
    if any(trigger.lower() in lowered for trigger in SURVEY_TRIGGERS):
        return TaskType.SURVEY
    if any(trigger.lower() in lowered for trigger in SINGLE_PAPER_TRIGGERS):
        return TaskType.SINGLE_PAPER
    if sum(1 for trigger in BACKGROUND_TRIGGERS if trigger in text) >= 2:
        return TaskType.BACKGROUND
    if any(trigger.lower() in lowered for trigger in SAVE_TRIGGERS):
        return TaskType.SAVE
    return TaskType.UNKNOWN

