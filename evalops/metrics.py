"""Aggregate evaluated Day5 records into summary metrics.

runner.py produces detailed records for each case; metrics.py converts those
records into pandas summaries and overall metrics. This module does not call
the Agent API, load datasets, generate reports, or write files.
"""

import pandas as pd


def summarize(records) -> pd.DataFrame:
    return pd.DataFrame(records)


def build_overall_metrics(records) -> dict:
    if not records:
        return {
            "total_cases": 0,
            "route_accuracy": 0.0,
            "tool_success_rate": 0.0,
            "citation_accuracy": 0.0,
            "hallucination_rate": 0.0,
        }

    summary = summarize(records)
    return {
        "total_cases": len(records),
        "route_accuracy": float(summary["route_pass"].mean()),
        "tool_success_rate": float(summary["tool_pass"].mean()),
        "citation_accuracy": float(summary["citation_pass"].mean()),
        "hallucination_rate": float(1.0 - summary["hallucination_pass"].mean()),
    }
