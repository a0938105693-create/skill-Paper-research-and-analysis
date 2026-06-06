from researchcritic.prompts import assembled_system_prompt, strip_outer_code_fence


def test_strip_outer_code_fence():
    text = "# Title\n\n```text\nhello\n```"

    assert strip_outer_code_fence(text) == "hello\n"


def test_assembled_prompt_contains_required_templates():
    prompt = assembled_system_prompt()

    assert "你是 ResearchCritic" in prompt
    assert "## 论文分析报告：[论文标题]" in prompt
    assert "所有观点必须基于论文内提供的证据。" in prompt
    assert "## 1. 领域全景与细分方向" in prompt
    assert "便于直接用于论文撰写或开题报告。" in prompt

