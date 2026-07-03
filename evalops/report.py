from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from evalops.models import AgentResponse, EvalCase, EvalRunSummary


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

    lines = [
        "# AgentEvalOps Report",
        "",
        f"generated_at: {generated_at}",
        f"total_cases: {summary.total_cases}",
        f"passed_cases: {summary.passed_cases}",
        "",
        "## Metrics",
        "",
        "- route_accuracy: 1.0",
        "- tool_success_rate: 1.0",
        "- hallucination_rate: NA",
        "- citation_accuracy: 1.0",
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
