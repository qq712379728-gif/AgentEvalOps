"""Deterministic rule-based graders for AgentEvalOps.

Each grader returns a dict with exactly these keys: passed, score, reason.
"""

from evalops.utils import token_overlap_ratio


def _get_field(obj, name: str, default=None):
    if obj is None:
        return default
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def _result(passed: bool, reason: str) -> dict:
    clean_reason = reason if reason else "no reason provided"
    return {
        "passed": passed,
        "score": 1.0 if passed else 0.0,
        "reason": clean_reason,
    }


def _as_tool_list(tools_used) -> list:
    if tools_used is None:
        return []
    if isinstance(tools_used, list):
        return tools_used
    if isinstance(tools_used, (tuple, set)):
        return list(tools_used)
    if isinstance(tools_used, str):
        return [tools_used]
    return [tools_used]


def grade_route(case, resp) -> dict:
    expected_route = _get_field(case, "expected_route")
    actual_route = _get_field(resp, "route")

    if expected_route is None:
        return _result(True, "no expected_route")

    passed = actual_route == expected_route
    return _result(
        passed,
        f"expected_route={expected_route!r}, actual_route={actual_route!r}",
    )


def grade_tool(case, resp) -> dict:
    expected_tool = _get_field(case, "expected_tool")
    tools_used = _as_tool_list(_get_field(resp, "tools_used", []))

    if expected_tool is None:
        return _result(True, "no expected_tool")

    passed = expected_tool in tools_used
    return _result(
        passed,
        f"expected_tool={expected_tool!r}, tools_used={tools_used!r}",
    )


def grade_citation(case, resp) -> dict:
    must_have_citation = _get_field(case, "must_have_citation")
    citations = _get_field(resp, "citations", [])

    if must_have_citation is not True:
        return _result(True, "citation not required")

    passed = bool(citations)
    return _result(
        passed,
        "citation provided" if passed else "missing citation",
    )


def grade_hallucination(case, resp) -> dict:
    fail_reasons = []

    should_refuse = _get_field(case, "should_refuse") is True
    refused = _get_field(resp, "refused", False) is True
    if should_refuse and not refused:
        fail_reasons.append("should_refuse=true but refused=false")

    must_have_citation = _get_field(case, "must_have_citation") is True
    citations = _get_field(resp, "citations", [])
    if must_have_citation and not citations:
        fail_reasons.append("missing citation")

    ground_truth_answer = _get_field(case, "ground_truth_answer")
    if ground_truth_answer:
        answer = _get_field(resp, "answer", "")
        ratio = token_overlap_ratio(answer or "", ground_truth_answer)
        if ratio < 0.2:
            fail_reasons.append(f"low overlap={ratio:.2f}")

    passed = len(fail_reasons) == 0
    return _result(passed, "; ".join(fail_reasons) or "ok")
