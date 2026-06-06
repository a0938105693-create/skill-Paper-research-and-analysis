from researchcritic.router import TaskType, route_user_text


def test_route_survey():
    assert route_user_text("请基于已分析论文生成领域综述") == TaskType.SURVEY


def test_route_single_paper():
    assert route_user_text("Title: Example\nAbstract: ...") == TaskType.SINGLE_PAPER


def test_route_background():
    text = "研究领域：A\n核心科学问题：B\n场景特点：C\n分析目标：D"
    assert route_user_text(text) == TaskType.BACKGROUND

