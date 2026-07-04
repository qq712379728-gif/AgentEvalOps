# AgentEvalOps Interview Pitch

## 30-Second Pitch

AgentEvalOps is a local-first evaluation framework for Agent services exposing
`POST /chat`. Instead of building another Agent demo, it evaluates Agent behavior
with a reproducible loop: JSONL dataset, client call, deterministic graders,
aggregate metrics, Markdown report, and CI checks.

## 2-Minute Project Explanation

I built AgentEvalOps because many Agent demos can show one successful answer but
do not provide repeatable evaluation, regression checks, or failure analysis.
This project keeps the evaluation stack small enough to run locally while still
showing the core engineering loop behind reliable Agent systems.

The framework starts from JSONL eval cases. The client layer can call any Agent
service with a compatible `/chat` endpoint, while the default runner uses a local
mock for offline reproducibility. Graders score route selection, tool use,
citation requirements, and a rule-based hallucination proxy. Metrics aggregate
the case-level records, and the report layer renders the result as Markdown so it
can be reviewed in GitHub. CI runs Ruff and pytest to catch regressions.

The important design choice is that AgentEvalOps evaluates an Agent; it is not
itself trying to be the Agent. That boundary keeps the project easy to test and
easy to extend later.

## Architecture Explanation

```text
dataset -> client -> graders -> metrics -> report -> CI
```

- `dataset`: JSONL eval cases describing expected route, tool, citation, refusal,
  and optional reference answer fields.
- `client`: HTTP adapter for compatible Agent services plus a local mock path for
  repeatable offline runs.
- `graders`: deterministic checks for a case/response pair.
- `metrics`: aggregation of case-level pass/fail fields into summary metrics.
- `report`: Markdown rendering for reviewable output.
- `CI`: Ruff and pytest checks to protect the evaluation loop.

## Metric Explanation

- `route_accuracy`: whether the Agent routed a case to the expected route.
- `tool_success_rate`: whether the expected tool appears in `tools_used` when a
  tool is required.
- `citation_accuracy`: whether responses include citations when citations are
  required.
- `hallucination_rate`: the failure rate for the local hallucination proxy.

## Why hallucination_rate Is A Proxy

I do not claim `hallucination_rate` is absolute truth verification. In this MVP,
it catches explicit local failure modes: a case should be refused but was not,
citations are required but missing, or the answer has very low token overlap with
the reference answer. That makes the metric explainable and deterministic, while
leaving room for future semantic or judge-based approaches.

## Why Markdown Report Instead Of Dashboard

The Day 7 goal is a reproducible engineering artifact, not a visualization
product. Markdown reports are cheap to generate, easy to diff, easy to review in
GitHub, and appropriate for CI workflows. A dashboard would be useful later, but
only after the core evaluation loop is stable.

## Why CI Matters For Agent Evaluation

An evaluation framework must be reliable itself. CI makes sure changes do not
silently break graders, metrics, reporting, or dataset loading. For Agent
projects, regression checks are more valuable than one-off demo success.

## Likely Interviewer Questions

### How does this differ from building another Agent?

Most Agent demos focus on performing a task. AgentEvalOps focuses on measuring
whether an Agent performs reliably. It can evaluate any compatible `/chat`
service, so the framework is separate from the Agent implementation.

### How do you avoid overclaiming hallucination detection?

I label the metric as a rule-based proxy. It only catches specific, deterministic
failure modes and does not claim semantic truth verification. The README and
report both state that limitation explicitly.

### How would you extend this framework later?

I would keep the current deterministic path as the baseline, then add richer
inputs such as traces and optional semantic graders. I would add a dashboard only
after the dataset, graders, metrics, report, and CI loop remain stable.
