from __future__ import annotations

from pathlib import Path

from evalops.client import LocalMockClient
from evalops.loader import load_eval_cases
from evalops.models import AgentResponse, EvalCase, EvalRunSummary
from evalops.report import write_markdown_report


DEFAULT_EVAL_PATH = Path("evals/sample_eval.jsonl")
DEFAULT_REPORT_PATH = Path("reports/latest_report.md")


def case_passed(case: EvalCase, response: AgentResponse) -> bool:
    route_matches = response.route == case.expected_route
    tools_match = all(tool in response.tools_used for tool in case.expected_tools)
    citation_matches = bool(response.citations) if case.must_have_citation else True
    return route_matches and tools_match and citation_matches


def run_eval(
    eval_path: str | Path = DEFAULT_EVAL_PATH,
    report_path: str | Path = DEFAULT_REPORT_PATH,
) -> EvalRunSummary:
    cases = load_eval_cases(eval_path)
    client = LocalMockClient()
    responses = [client.ask(case.question) for case in cases]
    passed_cases = sum(1 for case, response in zip(cases, responses) if case_passed(case, response))

    summary = EvalRunSummary(
        total_cases=len(cases),
        passed_cases=passed_cases,
        report_path=str(Path(report_path)),
    )
    write_markdown_report(summary, report_path, cases=cases, responses=responses)
    return summary


def main() -> None:
    summary = run_eval()
    print(f"Wrote report: {summary.report_path}")


if __name__ == "__main__":
    main()
