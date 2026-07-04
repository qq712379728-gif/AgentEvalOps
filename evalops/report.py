from __future__ import annotations

from pathlib import Path
from typing import Any

METRIC_ROWS = (
    ("Total cases", "total_cases"),
    ("Route accuracy", "route_accuracy"),
    ("Tool success rate", "tool_success_rate"),
    ("Citation accuracy", "citation_accuracy"),
    ("Hallucination rate", "hallucination_rate"),
)

CHECK_FIELDS = (
    ("route", "route_pass", "route_reason"),
    ("tool", "tool_pass", "tool_reason"),
    ("citation", "citation_pass", "citation_reason"),
    ("hallucination", "hallucination_pass", "hallucination_reason"),
)


def render_markdown(
    overall: dict,
    details: list[dict],
    title: str = "AgentEvalOps Evaluation Report",
) -> str:
    """Render overall metrics and detailed records as GitHub-friendly Markdown."""
    lines = [
        f"# {title}",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "| --- | --- |",
    ]
    lines.extend(_render_summary_rows(overall))
    lines.extend(
        [
            "",
            "## Metric details",
            "",
            "- route_accuracy: share of cases routed to the expected agent.",
            "- tool_success_rate: share of cases that used the expected tool when required.",
            "- citation_accuracy: share of cases satisfying citation requirements.",
            (
                "- hallucination_rate: rule-based proxy failure rate for refusal, citation, "
                "and answer-overlap checks; it is not an absolute truth verifier."
            ),
            "",
            "## Failed cases",
            "",
        ]
    )
    lines.extend(_render_failed_cases(details))
    lines.extend(["", "## Observations", ""])
    lines.extend(_render_observations(overall))
    lines.extend(["", "## Next actions", ""])
    lines.extend(_render_next_actions(overall))
    return "\n".join(lines).rstrip() + "\n"


def save_markdown_report(path: str, content: str) -> None:
    """Write UTF-8 Markdown text, creating parent directories automatically."""
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")


def _render_summary_rows(overall: dict) -> list[str]:
    return [
        f"| {_escape_table_cell(label)} | {_escape_table_cell(_format_value(overall.get(key)))} |"
        for label, key in METRIC_ROWS
    ]


def _render_failed_cases(details: list[dict]) -> list[str]:
    failed_records = [
        record
        for record in details
        if any(record.get(pass_field) is False for _, pass_field, _ in CHECK_FIELDS)
    ]
    if not failed_records:
        return ["No failed cases."]

    lines = [
        "| ID | Failed checks | Question | Reason |",
        "| --- | --- | --- | --- |",
    ]
    for record in failed_records:
        failed_checks = [
            check_name
            for check_name, pass_field, _ in CHECK_FIELDS
            if record.get(pass_field) is False
        ]
        reason = _record_failure_reason(record, failed_checks)
        lines.append(
            "| {id} | {checks} | {question} | {reason} |".format(
                id=_escape_table_cell(record.get("id", "")),
                checks=_escape_table_cell(", ".join(failed_checks)),
                question=_escape_table_cell(_truncate(record.get("question", ""), 120)),
                reason=_escape_table_cell(_truncate(reason, 180)),
            )
        )
    return lines


def _record_failure_reason(record: dict, failed_checks: list[str]) -> str:
    reasons = []
    for check_name, _, reason_field in CHECK_FIELDS:
        if check_name not in failed_checks:
            continue
        reason = record.get(reason_field)
        if reason:
            reasons.append(str(reason))
    return "; ".join(reasons) if reasons else "No reason provided."


def _render_observations(overall: dict) -> list[str]:
    route_accuracy = _metric_float(overall, "route_accuracy")
    tool_success_rate = _metric_float(overall, "tool_success_rate")
    citation_accuracy = _metric_float(overall, "citation_accuracy")
    hallucination_rate = _metric_float(overall, "hallucination_rate")

    observations = []
    if route_accuracy < 1.0:
        observations.append("- Route failures exist in this run.")
    if tool_success_rate < 1.0:
        observations.append("- Tool calling failures exist in this run.")
    if citation_accuracy < 1.0:
        observations.append("- Citation coverage failures exist in this run.")
    if hallucination_rate > 0.0:
        observations.append("- Hallucination proxy failures exist in this run.")

    if not observations:
        observations.append("- All checks passed in this run.")
    return observations


def _render_next_actions(overall: dict) -> list[str]:
    route_accuracy = _metric_float(overall, "route_accuracy")
    tool_success_rate = _metric_float(overall, "tool_success_rate")
    citation_accuracy = _metric_float(overall, "citation_accuracy")
    hallucination_rate = _metric_float(overall, "hallucination_rate")

    actions = []
    if route_accuracy < 1.0:
        actions.append("- Improve router rules for route failures.")
    if tool_success_rate < 1.0:
        actions.append("- Check tool names and tools_used normalization for tool failures.")
    if citation_accuracy < 1.0:
        actions.append("- Ensure cited answers include citation metadata.")
    if hallucination_rate > 0.0:
        actions.append("- Inspect refusal and ground-truth overlap failures.")

    if not actions:
        actions.append(
            "- Keep the smoke dataset and report tests stable as the evaluation loop evolves."
        )
    return actions


def _format_value(value: Any) -> str:
    if value is None:
        return "NA"
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)


def _metric_float(overall: dict, key: str) -> float:
    value = overall.get(key, 0.0)
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _truncate(value: Any, max_length: int) -> str:
    text = str(value)
    if len(text) <= max_length:
        return text
    return text[: max_length - 3].rstrip() + "..."


def _escape_table_cell(value: Any) -> str:
    return str(value).replace("\n", " ").replace("|", "\\|").strip()
