from pathlib import Path

from researchcritic.agent import ResearchCriticAgent
from researchcritic.models import PaperMemory


def test_agent_requires_frame(tmp_path: Path):
    agent = ResearchCriticAgent(workspace=tmp_path)

    try:
        agent.analysis_messages("paper")
    except ValueError:
        pass
    else:
        raise AssertionError("missing research frame should fail")


def test_agent_builds_survey_messages(tmp_path: Path):
    agent = ResearchCriticAgent(workspace=tmp_path)
    agent.set_research_frame(
        domain="robotics",
        core_scientific_question="How to validate embodied agents?",
        scenario_characteristics="long-horizon tasks",
        user_goal="survey",
    )
    agent.add_paper_memory(
        PaperMemory(
            paper_id="P01",
            title="A Robotics Paper",
            problem="Validation",
            core_method="Benchmarking",
            key_evidence="Reports task success",
        )
    )

    messages = agent.survey_messages()

    assert messages[0]["role"] == "system"
    assert "A Robotics Paper" in messages[1]["content"]
