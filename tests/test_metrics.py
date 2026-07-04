import pandas as pd

from evalops.metrics import build_overall_metrics, summarize


def test_build_overall_metrics_from_two_records():
    records = [
        {
            "route_pass": True,
            "tool_pass": True,
            "citation_pass": True,
            "hallucination_pass": True,
        },
        {
            "route_pass": False,
            "tool_pass": True,
            "citation_pass": False,
            "hallucination_pass": False,
        },
    ]

    metrics = build_overall_metrics(records)

    assert metrics == {
        "total_cases": 2,
        "route_accuracy": 0.5,
        "tool_success_rate": 1.0,
        "citation_accuracy": 0.5,
        "hallucination_rate": 0.5,
    }


def test_build_overall_metrics_empty_records_returns_zeros():
    metrics = build_overall_metrics([])

    assert metrics == {
        "total_cases": 0,
        "route_accuracy": 0.0,
        "tool_success_rate": 0.0,
        "citation_accuracy": 0.0,
        "hallucination_rate": 0.0,
    }


def test_summarize_returns_dataframe_with_expected_columns_without_mutation():
    records = [
        {
            "id": "case-1",
            "route_pass": True,
            "tool_pass": False,
            "citation_pass": True,
            "hallucination_pass": True,
        }
    ]

    summary = summarize(records)

    assert isinstance(summary, pd.DataFrame)
    assert list(summary.columns) == [
        "id",
        "route_pass",
        "tool_pass",
        "citation_pass",
        "hallucination_pass",
    ]
    assert records == [
        {
            "id": "case-1",
            "route_pass": True,
            "tool_pass": False,
            "citation_pass": True,
            "hallucination_pass": True,
        }
    ]
