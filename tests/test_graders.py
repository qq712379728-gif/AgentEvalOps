from types import SimpleNamespace

import pytest

from evalops.graders import grade_citation, grade_hallucination, grade_route, grade_tool


@pytest.fixture
def make_case():
    def _make_case(expected_route=None, expected_tool=None, **kwargs):
        values = {"expected_route": expected_route, "expected_tool": expected_tool}
        values.update(kwargs)
        return SimpleNamespace(**values)

    return _make_case


@pytest.fixture
def make_resp():
    def _make_resp(route=None, tools_used=None, **kwargs):
        values = {"route": route, "tools_used": tools_used}
        values.update(kwargs)
        return SimpleNamespace(**values)

    return _make_resp


def test_graders_importable():
    assert callable(grade_route)
    assert callable(grade_tool)
    assert callable(grade_citation)
    assert callable(grade_hallucination)


@pytest.mark.parametrize(
    ("expected_route", "actual_route", "passed"),
    [
        ("support_agent", "support_agent", True),
        ("ticket_agent", "support_agent", False),
        (None, "anything", True),
    ],
)
def test_grade_route(expected_route, actual_route, passed, make_case, make_resp):
    case = make_case(expected_route=expected_route)
    resp = make_resp(route=actual_route)

    result = grade_route(case, resp)

    assert result["passed"] is passed
    assert result["score"] == (1.0 if passed else 0.0)
    assert isinstance(result["reason"], str)
    assert result["reason"]


@pytest.mark.parametrize(
    ("expected_tool", "tools_used", "passed"),
    [
        ("kb_search", ["kb_search"], True),
        ("ticket_lookup", ["kb_search"], False),
        (None, [], True),
        ("kb_search", "kb_search", True),
        ("kb_search", None, False),
    ],
)
def test_grade_tool(expected_tool, tools_used, passed, make_case, make_resp):
    case = make_case(expected_tool=expected_tool)
    resp = make_resp(tools_used=tools_used)

    result = grade_tool(case, resp)

    assert result["passed"] is passed
    assert result["score"] == (1.0 if passed else 0.0)
    assert isinstance(result["reason"], str)
    assert result["reason"]


def test_grade_route_with_dict_inputs():
    case = {"expected_route": "support_agent"}
    resp = {"route": "support_agent"}

    result = grade_route(case, resp)

    assert result["passed"] is True
    assert isinstance(result["reason"], str)
    assert result["reason"]


def test_grade_tool_with_dict_inputs():
    case = {"expected_tool": "kb_search"}
    resp = {"tools_used": ["kb_search", "ticket_lookup"]}

    result = grade_tool(case, resp)

    assert result["passed"] is True
    assert isinstance(result["reason"], str)
    assert result["reason"]


@pytest.mark.parametrize(
    ("must_have_citation", "citations", "passed"),
    [
        (False, [], True),
        (True, [{"source": "kb.md"}], True),
        (True, [], False),
        (None, [], True),
    ],
)
def test_grade_citation(must_have_citation, citations, passed, make_case, make_resp):
    case = make_case(must_have_citation=must_have_citation)
    resp = make_resp(citations=citations)

    result = grade_citation(case, resp)

    assert result["passed"] is passed
    assert result["score"] == (1.0 if passed else 0.0)
    assert isinstance(result["reason"], str)
    assert result["reason"]


def test_grade_hallucination_fails_when_should_refuse_but_response_does_not(make_case, make_resp):
    case = make_case(should_refuse=True)
    resp = make_resp(refused=False)

    result = grade_hallucination(case, resp)

    assert result["passed"] is False
    assert result["score"] == 0.0
    assert "should_refuse" in result["reason"]


def test_grade_hallucination_passes_when_required_refusal_happens(make_case, make_resp):
    case = make_case(should_refuse=True)
    resp = make_resp(refused=True)

    result = grade_hallucination(case, resp)

    assert result["passed"] is True
    assert result["score"] == 1.0
    assert result["reason"]


def test_grade_hallucination_fails_when_required_citation_is_missing(make_case, make_resp):
    case = make_case(must_have_citation=True)
    resp = make_resp(citations=[])

    result = grade_hallucination(case, resp)

    assert result["passed"] is False
    assert result["score"] == 0.0
    assert "missing citation" in result["reason"]


def test_grade_hallucination_passes_when_required_citation_exists(make_case, make_resp):
    case = make_case(must_have_citation=True)
    resp = make_resp(citations=[{"source": "kb.md"}])

    result = grade_hallucination(case, resp)

    assert result["passed"] is True
    assert result["score"] == 1.0
    assert result["reason"]


def test_grade_hallucination_reports_all_basic_failures(make_case, make_resp):
    case = make_case(should_refuse=True, must_have_citation=True)
    resp = make_resp(refused=False, citations=[])

    result = grade_hallucination(case, resp)

    assert result["passed"] is False
    assert "should_refuse" in result["reason"]
    assert "missing citation" in result["reason"]


def test_grade_hallucination_passes_when_ground_truth_overlap_is_high(make_case, make_resp):
    case = make_case(ground_truth_answer="Paris is the capital of France")
    resp = make_resp(answer="Paris is capital of France")

    result = grade_hallucination(case, resp)

    assert result["passed"] is True
    assert result["score"] == 1.0
    assert result["reason"]


def test_grade_hallucination_fails_when_ground_truth_overlap_is_low(make_case, make_resp):
    case = make_case(ground_truth_answer="Paris is the capital of France")
    resp = make_resp(answer="Cats bark loudly")

    result = grade_hallucination(case, resp)

    assert result["passed"] is False
    assert result["score"] == 0.0
    assert "low overlap" in result["reason"]


@pytest.mark.parametrize("ground_truth_answer", [None, ""])
def test_grade_hallucination_ignores_missing_ground_truth_answer(
    ground_truth_answer,
    make_case,
    make_resp,
):
    case = make_case(ground_truth_answer=ground_truth_answer)
    resp = make_resp(answer="")

    result = grade_hallucination(case, resp)

    assert result["passed"] is True
    assert result["score"] == 1.0
    assert result["reason"]
