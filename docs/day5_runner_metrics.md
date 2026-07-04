# Day5 Runner and Metrics Scope

## runner.py responsibility

- load JSONL eval cases
- call the target Agent through `post_chat`
- normalize raw Agent responses into `AgentResponse`
- run the four deterministic graders
- save raw JSONL records
- return detailed records

## metrics.py responsibility

- convert detailed records into a pandas DataFrame with `summarize(records)`
- compute exactly these overall metrics:
  - `route_accuracy`
  - `tool_success_rate`
  - `citation_accuracy`
  - `hallucination_rate`

`hallucination_rate` is the failed hallucination case ratio:

```text
failed_hallucination_cases / total_cases
```

It is not the hallucination pass rate.

## Day5 non-goals

- Markdown report generation
- Dashboard or Streamlit
- GitHub Actions or CI
- async execution
- concurrency
- retry or backoff
- semantic judge or LLM-as-a-judge
