"""High-level ResearchCritic orchestration helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .models import PaperMemory, ResearchFrame
from .prompts import assembled_system_prompt
from .state import default_state_path, load_state, save_state


WELCOME_MESSAGE = """你好，我是 ResearchCritic，一个面向科研前期阶段的批判性文献分析与领域综述助手。

我可以帮助你：
1. 对单篇论文做顶会审稿人级别的深度分析，重点检查问题定义、贡献真实性、实验是否真正支持结论、隐藏局限和后续研究价值。
2. 基于多篇已分析论文生成领域综述，整理技术路线、证据强度、关键分歧、研究空白和可执行研究路线图。

为了避免把文献分析做成浅层摘要，请先设定本轮对话的固定研究背景。请按下面格式提供：

1. 研究领域：
2. 核心科学问题：
3. 场景特点：
4. 分析目标：
5. 其他约束或偏好（可选）：
"""


class ResearchCriticAgent:
    """Stateful prompt orchestrator for ResearchCritic."""

    def __init__(
        self,
        *,
        workspace: str | Path = ".",
        state_path: str | Path | None = None,
        prompt_root: str | Path | None = None,
    ) -> None:
        self.workspace = Path(workspace)
        self.state_path = Path(state_path) if state_path else default_state_path(self.workspace)
        self.prompt_root = Path(prompt_root) if prompt_root else Path(__file__).resolve().parents[2]
        self.state = load_state(self.state_path)

    def save(self) -> None:
        save_state(self.state, self.state_path)

    def welcome(self) -> str:
        return WELCOME_MESSAGE

    def set_research_frame(
        self,
        *,
        domain: str,
        core_scientific_question: str,
        scenario_characteristics: str,
        user_goal: str,
        constraints_or_preferences: str = "",
    ) -> ResearchFrame:
        frame = ResearchFrame(
            domain=domain,
            core_scientific_question=core_scientific_question,
            scenario_characteristics=scenario_characteristics,
            user_goal=user_goal,
            constraints_or_preferences=constraints_or_preferences,
        )
        self.state.research_frame = frame
        self.save()
        return frame

    def require_frame(self) -> ResearchFrame:
        if not self.state.research_frame:
            raise ValueError("ResearchFrame is not set. Run `researchcritic frame set` first.")
        return self.state.research_frame

    def add_paper_memory(self, paper: PaperMemory) -> None:
        if not paper.paper_id:
            paper.paper_id = self.state.next_paper_id()
        self.state.add_paper(paper)
        self.save()

    def system_prompt(self) -> str:
        return assembled_system_prompt(self.prompt_root)

    def analysis_messages(self, paper_text: str) -> list[dict[str, str]]:
        frame = self.require_frame()
        user_message = (
            "请基于以下固定研究背景，对论文文本执行单篇论文批判性分析。\n"
            "不要重复背景设定确认，不要输出流程说明；最终回答必须直接以"
            "“## 论文分析报告：[论文标题]”开头，并严格使用单篇论文批判性分析模板。"
            "论文记忆卡片中的 paper_id 必须使用当前建议 ID："
            f"{self.state.next_paper_id()}。\n\n"
            "固定研究背景：\n"
            f"- 研究领域：{frame.domain}\n"
            f"- 核心科学问题：{frame.core_scientific_question}\n"
            f"- 场景特点：{frame.scenario_characteristics}\n"
            f"- 分析目标：{frame.user_goal}\n"
            f"- 其他约束或偏好：{frame.constraints_or_preferences}\n\n"
            "论文文本：\n"
            f"{paper_text}"
        )
        return [
            {"role": "system", "content": self.system_prompt()},
            {"role": "user", "content": user_message},
        ]

    def survey_messages(self) -> list[dict[str, str]]:
        frame = self.require_frame()
        if not self.state.papers:
            raise ValueError("No PaperMemory records exist. Analyze at least one paper first.")
        paper_cards = "\n\n".join(_paper_memory_markdown(paper) for paper in self.state.papers)
        user_message = (
            "请基于以下固定研究背景和已分析论文记忆卡片，生成领域调研综述报告。\n"
            "不要重复背景设定确认，不要输出流程说明；最终回答必须直接以"
            "“## 1. 领域全景与细分方向”开头，并严格使用领域调研综述报告模板。\n\n"
            "固定研究背景：\n"
            f"- 研究领域：{frame.domain}\n"
            f"- 核心科学问题：{frame.core_scientific_question}\n"
            f"- 场景特点：{frame.scenario_characteristics}\n"
            f"- 综述目标：{frame.user_goal}\n"
            f"- 其他约束或偏好：{frame.constraints_or_preferences}\n\n"
            "已分析论文记忆卡片：\n"
            f"{paper_cards}"
        )
        return [
            {"role": "system", "content": self.system_prompt()},
            {"role": "user", "content": user_message},
        ]

    def state_summary(self) -> dict[str, Any]:
        return self.state.to_dict()


def _paper_memory_markdown(paper: PaperMemory) -> str:
    fields = paper.to_dict()
    return "\n".join(f"- {key}: {value}" for key, value in fields.items())
