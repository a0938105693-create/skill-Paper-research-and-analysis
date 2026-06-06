"""Sectioned report generation.

This module supports a higher-quality workflow than one-shot report generation:
generate each report section with a dedicated model call, passing a compact
summary of earlier sections as context.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Callable

from .agent import ResearchCriticAgent
from .llm import run_openai_compatible_chat
from .tools import load_paper


@dataclass(frozen=True, slots=True)
class SectionSpec:
    number: str
    heading: str
    objective: str


SINGLE_PAPER_SECTIONS: tuple[SectionSpec, ...] = (
    SectionSpec(
        "0",
        "### 0. 分析上下文与证据覆盖度",
        "填充固定研究背景、论文信息、输入覆盖范围和证据覆盖度。必须明确哪些判断因证据缺失而不可下结论。",
    ),
    SectionSpec(
        "1",
        "### 1. 一句话结论",
        "用 1-3 句话给出严格审稿人的总判断，避免展开细节。",
    ),
    SectionSpec(
        "2",
        "### 2. 论文试图解决的科学问题",
        "重构作者声称的问题、严格科学问题和与用户研究背景的关系。",
    ),
    SectionSpec(
        "3",
        "### 3. 方法与贡献拆解",
        "拆解方法主线、声称贡献和实际贡献审查，区分真实创新与组件组合。",
    ),
    SectionSpec(
        "4",
        "### 4. 关键实验与数据证据审查",
        "审查实验设置、核心结果、指标匹配、基线公平性、消融、统计可靠性和复现性。",
    ),
    SectionSpec(
        "5",
        "### 5. 逻辑链条审查",
        "拆解前提假设、方法设计、观察、作者结论和审稿判断，指出逻辑跳跃。",
    ),
    SectionSpec(
        "6",
        "### 6. 优点分析",
        "列出真正有证据支撑的优点，并说明对用户研究背景的启发。",
    ),
    SectionSpec(
        "7",
        "### 7. 局限性与潜在问题",
        "挖掘作者承认和未充分讨论的局限，并按严重性判断对核心结论的影响。",
    ),
    SectionSpec(
        "8",
        "### 8. 作为顶会审稿人的评分",
        "给出 1-10 分维度评分表，分数必须与前文证据强度一致。",
    ),
    SectionSpec(
        "9",
        "### 9. 接收倾向与审稿意见",
        "给出顶会审稿式接收倾向、主要理由和最需要补强的三项内容。",
    ),
    SectionSpec(
        "10",
        "### 10. 对用户研究的启发",
        "提炼可借鉴思想、不可盲目继承部分、新研究问题和后续实验。",
    ),
    SectionSpec(
        "11",
        "### 11. 论文记忆卡片",
        "生成 YAML 论文记忆卡片，paper_id 必须使用建议编号。",
    ),
    SectionSpec(
        "12",
        "### 12. 最终判断",
        "总结该论文是否值得跟进、应如何使用、以及它不能证明什么。最后询问是否保存或继续分析下一篇。",
    ),
)


def build_section_messages(
    *,
    agent: ResearchCriticAgent,
    paper_text: str,
    section: SectionSpec,
    prior_context: str,
    paper_id: str,
    report_title: str | None = None,
    paper_digest: str = "",
    paper_metadata: str = "",
) -> list[dict[str, str]]:
    frame = agent.require_frame()
    title_line = f"## 论文分析报告：{report_title}" if report_title else "## 论文分析报告：[论文标题]"
    user_message = (
        "你正在以分段模式生成单篇论文批判性分析报告。"
        "本次只生成指定章节，不要生成其他章节，不要输出流程说明。\n\n"
        "全局报告标题：\n"
        f"{title_line}\n\n"
        "固定研究背景：\n"
        f"- 研究领域：{frame.domain}\n"
        f"- 核心科学问题：{frame.core_scientific_question}\n"
        f"- 场景特点：{frame.scenario_characteristics}\n"
        f"- 分析目标：{frame.user_goal}\n"
        f"- 其他约束或偏好：{frame.constraints_or_preferences}\n\n"
        "当前章节：\n"
        f"{section.heading}\n\n"
        "当前章节目标：\n"
        f"{section.objective}\n\n"
        "硬性要求：\n"
        f"- 输出必须直接以“{section.heading}”开头。\n"
        "- 只写当前章节，不得提前写后续章节。\n"
        "- 必须与前文上下文保持一致；若前文已标注证据不足，本节不得擅自提高结论可信度。\n"
        "- 所有批判必须基于论文文本或前文已生成结论；缺证据时必须明确说无法判断。\n"
        "- 必须主动审查实验是否真正支撑作者结论，而不是只复述作者结论。\n"
        "- 必须区分任务最终目标、代理行为代理指标、相关性证据和因果证据；不得把代理指标提升直接等同于问题已解决。\n"
        "- 必须审查基线公平性，包括信息量、外部记忆、上下文长度、token/compute预算、工具调用、oracle信息、调参充分性和数据泄漏风险；若论文未控制这些因素，应明确降级证据强度。\n"
        "- 必须审查统计可靠性，包括重复次数、随机种子、方差、置信区间、显著性检验和结果稳定性；缺失时要指出哪些比较只能作为趋势观察。\n"
        "- 必须提出至少一个强替代解释，并说明论文是否排除了该替代解释。\n"
        f"- 如果本节需要 paper_id，必须使用：{paper_id}。\n\n"
        "前文上下文摘要或已生成内容：\n"
        f"{prior_context or '（尚无前文；这是报告第一节。）'}\n\n"
        "论文结构化 digest / evidence cards（如有）：\n"
        f"{paper_digest or '（未提供 digest；请仅基于论文全文判断。）'}\n\n"
        "论文元数据（如有）：\n"
        f"{paper_metadata or '（未提供额外元数据。）'}\n\n"
        "论文文本：\n"
        f"{paper_text}"
    )
    return [
        {"role": "system", "content": agent.system_prompt()},
        {"role": "user", "content": user_message},
    ]


def generate_sectioned_analysis(
    *,
    agent: ResearchCriticAgent,
    paper_path: str | Path,
    base_dir: str | Path,
    api_key: str,
    base_url: str,
    model: str,
    out_path: str | Path,
    reasoning_effort: str | None = "high",
    thinking: bool = False,
    max_tokens_per_section: int | None = 2500,
    context_chars: int = 9000,
    sections: set[str] | None = None,
    digest_path: str | Path | None = None,
    paper_metadata: str = "",
    on_section: Callable[[SectionSpec, str], None] | None = None,
) -> Path:
    paper_text = load_paper(paper_path, base_dir)
    paper_digest = ""
    if digest_path:
        paper_digest = load_paper(digest_path, base_dir)
    paper_id = agent.state.next_paper_id()
    title = _extract_metadata_title(paper_metadata) or _extract_title(paper_text)
    report_parts = [f"## 论文分析报告：{title or '[论文标题]'}\n"]
    prior_context = ""
    output = Path(out_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    selected_sections = [
        section for section in SINGLE_PAPER_SECTIONS if sections is None or section.number in sections
    ]
    if not selected_sections:
        raise ValueError("No matching sections selected.")

    for section in selected_sections:
        messages = build_section_messages(
            agent=agent,
            paper_text=paper_text,
            section=section,
            prior_context=prior_context[-context_chars:],
            paper_id=paper_id,
            report_title=title,
            paper_digest=paper_digest,
            paper_metadata=paper_metadata,
        )
        result = run_openai_compatible_chat(
            messages=messages,
            api_key=api_key,
            base_url=base_url,
            model=model,
            reasoning_effort=reasoning_effort,
            extra_body={"thinking": {"type": "enabled"}} if thinking else None,
            max_tokens=max_tokens_per_section,
        )
        section_text = result.content.strip()
        if not section_text.startswith(section.heading):
            section_text = f"{section.heading}\n\n{section_text}"
        report_parts.append(section_text + "\n")
        prior_context = _compress_prior_context(report_parts)
        output.with_suffix(output.suffix + ".part.md").write_text(
            "\n".join(report_parts),
            encoding="utf-8",
        )
        if on_section:
            on_section(section, section_text)

    output.write_text("\n".join(report_parts).rstrip() + "\n", encoding="utf-8")
    return output


def _extract_title(paper_text: str) -> str:
    for line in paper_text.splitlines():
        if line.lower().startswith("title:"):
            return line.split(":", 1)[1].strip()
    return ""


def _extract_metadata_title(paper_metadata: str) -> str:
    if not paper_metadata:
        return ""
    try:
        data = json.loads(paper_metadata)
    except json.JSONDecodeError:
        return ""
    title = data.get("title")
    return title.strip() if isinstance(title, str) else ""


def _compress_prior_context(parts: list[str], *, max_chars: int = 12000) -> str:
    text = "\n".join(parts)
    if len(text) <= max_chars:
        return text
    return text[-max_chars:]
