from researchcritic.models import PaperMemory, ProjectState, ResearchFrame


def test_project_state_round_trip():
    state = ProjectState(
        research_frame=ResearchFrame(
            domain="medical imaging",
            core_scientific_question="Does multimodal learning improve external validity?",
            scenario_characteristics="small datasets and cross-site validation",
            user_goal="proposal literature review",
        )
    )
    state.add_paper(
        PaperMemory(
            paper_id=state.next_paper_id(),
            title="Example Paper",
            problem="A problem",
            core_method="A method",
        )
    )

    restored = ProjectState.from_dict(state.to_dict())

    assert restored.research_frame is not None
    assert restored.research_frame.domain == "medical imaging"
    assert restored.papers[0].paper_id == "P01"
    assert restored.next_paper_id() == "P02"


def test_duplicate_paper_id_is_rejected():
    state = ProjectState()
    state.add_paper(PaperMemory(paper_id="P01", title="A"))

    try:
        state.add_paper(PaperMemory(paper_id="P01", title="B"))
    except ValueError as exc:
        assert "paper_id already exists" in str(exc)
    else:
        raise AssertionError("duplicate paper id should fail")
