"""Dataset runner orchestration.

The Day5 runner functions load JSONL cases, call the target Agent, normalize
responses, execute graders, and produce detailed raw records. The local
run_eval entrypoint also writes the Day6 Markdown report.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from evalops.client import LocalMockClient, post_chat, save_raw_response
from evalops.graders import grade_citation, grade_hallucination, grade_route, grade_tool
from evalops.loader import load_eval_cases as _load_eval_cases
from evalops.metrics import build_overall_metrics
from evalops.models import AgentResponse, EvalCase, EvalRunSummary
from evalops.report import render_markdown, save_markdown_report

DEFAULT_EVAL_PATH = Path("evals/sample_eval.jsonl")
DEFAULT_REPORT_PATH = Path("reports/latest_report.md")


def load_eval_cases(dataset_path: str) -> list:
    return _load_eval_cases(dataset_path)


def normalize_agent_response(data: dict):
    normalized = {
        **data,
        "tools_used": data.get("tools_used", []),
        "citations": data.get("citations", []),
        "refused": data.get("refused", False),
    }
    return AgentResponse.model_validate(normalized)


def evaluate_case(case, response) -> dict:
    route_result = grade_route(case, response)
    tool_result = grade_tool(case, response)
    citation_result = grade_citation(case, response)
    hallucination_result = grade_hallucination(case, response)

    return {
        "id": case.id,
        "question": case.question,
        "answer": response.answer,
        "route": response.route,
        "tools_used": response.tools_used,
        "citations": response.citations,
        "refused": response.refused,
        "route_pass": bool(route_result["passed"]),
        "route_score": route_result["score"],
        "route_reason": route_result["reason"],
        "tool_pass": bool(tool_result["passed"]),
        "tool_score": tool_result["score"],
        "tool_reason": tool_result["reason"],
        "citation_pass": bool(citation_result["passed"]),
        "citation_score": citation_result["score"],
        "citation_reason": citation_result["reason"],
        "hallucination_pass": bool(hallucination_result["passed"]),
        "hallucination_score": hallucination_result["score"],
        "hallucination_reason": hallucination_result["reason"],
    }


def run_dataset(
    dataset_path: str,
    base_url: str,
    session=None,
    timeout=(3.0, 30.0),
    raw_output_path: str = "raw_responses/latest.jsonl",
) -> list:
    records = []
    for case in load_eval_cases(dataset_path):
        payload = {"message": case.question}
        raw_response = post_chat(base_url, payload, session=session, timeout=timeout)
        response = normalize_agent_response(raw_response)
        detailed_record = evaluate_case(case, response)
        records.append(detailed_record)
        save_raw_response(
            raw_output_path,
            {
                "case_id": case.id,
                "question": case.question,
                "raw_response": raw_response,
                "detailed_record": detailed_record,
            },
        )

    return records


def case_passed(case: EvalCase, response: AgentResponse) -> bool:
    route_matches = response.route == case.expected_route
    tools_match = all(tool in response.tools_used for tool in case.expected_tools)
    citation_matches = bool(response.citations) if case.must_have_citation else True
    return route_matches and tools_match and citation_matches


def _coerce_agent_response(response) -> AgentResponse:
    if isinstance(response, AgentResponse):
        return response
    return normalize_agent_response(response)


def _record_passed(record: dict) -> bool:
    return all(
        record[pass_field]
        for pass_field in (
            "route_pass",
            "tool_pass",
            "citation_pass",
            "hallucination_pass",
        )
    )


def run_eval(
    eval_path: str | Path = DEFAULT_EVAL_PATH,
    report_path: str | Path = DEFAULT_REPORT_PATH,
) -> EvalRunSummary:
    cases = load_eval_cases(eval_path)
    client = LocalMockClient()
    records = []
    for case in cases:
        response = _coerce_agent_response(client.ask(case.question))
        records.append(evaluate_case(case, response))

    overall = build_overall_metrics(records)
    markdown = render_markdown(overall, records)
    save_markdown_report(str(report_path), markdown)

    summary = EvalRunSummary(
        total_cases=len(cases),
        passed_cases=sum(1 for record in records if _record_passed(record)),
        report_path=str(Path(report_path)),
    )
    return summary


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run AgentEvalOps evaluation.")
    parser.add_argument(
        "--dataset",
        default=str(DEFAULT_EVAL_PATH),
        help="Path to JSONL eval cases.",
    )
    parser.add_argument(
        "--output",
        default=str(DEFAULT_REPORT_PATH),
        help="Path to Markdown report.",
    )
    args = parser.parse_args(argv)

    summary = run_eval(args.dataset, args.output)
    print(f"Wrote report: {summary.report_path}")


if __name__ == "__main__":
    main()
