from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from evalops.models import AgentResponse, EvalCase, EvalRunSummary


def _format_ratio(matches: int, total: int) -> str:
    if total == 0:
        return "NA"
    return f"{matches / total:.1f}"


def _response_at(responses: list[AgentResponse], index: int) -> AgentResponse | None:
    if index >= len(responses):
        return None
    return responses[index]


def _calculate_metrics(
    summary: EvalRunSummary,
    cases: list[EvalCase],
    responses: list[AgentResponse],
) -> dict[str, str]:
    if not cases:
        return {
            "route_accuracy": _format_ratio(summary.passed_cases, summary.total_cases),
            "tool_success_rate": "NA",
            "hallucination_rate": "NA",
            "citation_accuracy": "NA",
        }

    route_matches = 0
    tool_matches = 0
    citation_matches = 0
    for index, case in enumerate(cases):
        response = _response_at(responses, index)
        if response is None:
            continue
        if response.route == case.expected_route:
            route_matches += 1
        if all(tool in response.tools_used for tool in case.expected_tools):
            tool_matches += 1
        if not case.must_have_citation or response.citations:
            citation_matches += 1

    total_cases = len(cases)
    return {
        "route_accuracy": _format_ratio(route_matches, total_cases),
        "tool_success_rate": _format_ratio(tool_matches, total_cases),
        "hallucination_rate": "NA",
        "citation_accuracy": _format_ratio(citation_matches, total_cases),
    }


def write_markdown_report(
    summary: EvalRunSummary,
    output_path: str | Path,
    cases: Iterable[EvalCase] | None = None,
    responses: Iterable[AgentResponse] | None = None,
) -> str:
    report_path = Path(output_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    generated_at = datetime.now(timezone.utc).isoformat()
    case_list = list(cases or [])
    response_list = list(responses or [])
    metrics = _calculate_metrics(summary, case_list, response_list)

    lines = [
        "# AgentEvalOps Report",
        "",
        f"generated_at: {generated_at}",
        f"total_cases: {summary.total_cases}",
        f"passed_cases: {summary.passed_cases}",
        "",
        "## Metrics",
        "",
        f"- route_accuracy: {metrics['route_accuracy']}",
        f"- tool_success_rate: {metrics['tool_success_rate']}",
        f"- hallucination_rate: {metrics['hallucination_rate']}",
        f"- citation_accuracy: {metrics['citation_accuracy']}",
    ]

    if case_list:
        lines.extend(["", "## Cases", ""])
        for index, case in enumerate(case_list):
            response = response_list[index] if index < len(response_list) else None
            lines.append(f"### {case.id}")
            lines.append("")
            lines.append(f"- question: {case.question}")
            lines.append(f"- expected_route: {case.expected_route}")
            if response is not None:
                lines.append(f"- actual_route: {response.route}")
                lines.append(f"- citations: {', '.join(response.citations)}")
            lines.append("")

    report_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return str(report_path)
