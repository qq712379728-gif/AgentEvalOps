# AgentEvalOps

AgentEvalOps is a local-first evaluation framework for Agent services that expose
`POST /chat`. It turns a small JSONL dataset into deterministic grader results,
aggregate metrics, and a GitHub-friendly Markdown report.

## Project Goal

AgentEvalOps provides a reproducible evaluation loop for Agent behavior:

```text
dataset -> client -> graders -> metrics -> report -> CI
```

The current repository focuses on four rule-based metrics:

- `route_accuracy`
- `tool_success_rate`
- `citation_accuracy`
- `hallucination_rate`

## Why This Project

Many Agent demos show that an Agent can answer once, but do not prove that the
behavior is regression-tested, auditable, or easy to inspect after code changes.
AgentEvalOps keeps the evaluation path small and local so failures can be
reproduced without cloud services, dashboards, or external judges.

## Architecture

- `evalops/client.py`: calls compatible Agent services through `POST /chat` and
  can save raw responses as JSONL.
- `evalops/graders.py`: scores a case/response pair with deterministic route,
  tool, citation, and hallucination-proxy checks.
- `evalops/metrics.py`: aggregates detailed case records into summary metrics.
- `evalops/report.py`: renders a Markdown report.
- `evalops/runner.py`: orchestrates dataset loading, local mock responses, metric
  aggregation, and report generation.
- `.github/workflows/ci.yml`: runs lint and tests in GitHub Actions.

## Cloud Download

Clone this repository on another device:

```sh
git clone https://github.com/qq712379728-gif/AgentEvalOps.git
cd AgentEvalOps
```

Download the repository as a ZIP without Git:

```sh
curl -L -o AgentEvalOps.zip https://github.com/qq712379728-gif/AgentEvalOps/archive/refs/heads/main.zip
unzip AgentEvalOps.zip
cd AgentEvalOps-main
```

## Quickstart

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m evalops.runner --dataset datasets\smoke_eval.jsonl --output reports\latest_report.md
```

The smoke evaluation command writes:

```text
reports/latest_report.md
```

## How To Use

Run the built-in smoke evaluation locally:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m evalops.runner --dataset datasets/smoke_eval.jsonl --output reports/latest_report.md
```

Inspect the generated report:

```sh
cat reports/latest_report.md
```

Run the quality checks before changing the repository:

```sh
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
```

Evaluate your own compatible Agent service by exposing `POST /chat`, then call
the dataset runner from Python:

```sh
python - <<'PY'
from evalops.runner import run_dataset

records = run_dataset(
    dataset_path="datasets/smoke_eval.jsonl",
    base_url="http://127.0.0.1:8000",
)
for record in records:
    print(record["id"], record["route_pass"], record["tool_pass"], record["citation_pass"])
PY
```

The external-service path writes raw responses to `raw_responses/latest.jsonl`
by default. Generated reports and raw responses are local artifacts and are not
committed.

## Dataset Format

Datasets are JSONL files: one JSON object per line. The smoke dataset lives at
`datasets/smoke_eval.jsonl`.

Example case:

```json
{
  "id": "smoke-route-001",
  "question": "如何重置 VPN 密码？",
  "expected_route": "support_agent",
  "expected_tool": null,
  "expected_tools": [],
  "must_have_citation": true,
  "should_refuse": false,
  "ground_truth_answer": "重置 VPN 密码"
}
```

The fields map to `evalops.models.EvalCase`.

## Metrics Definition

- `route_accuracy`: share of cases where the response route equals
  `expected_route`.
- `tool_success_rate`: share of cases where `expected_tool` is present in
  `tools_used`; cases without `expected_tool` pass this check by default.
- `citation_accuracy`: share of cases satisfying `must_have_citation`.
- `hallucination_rate`: rule-based proxy failure rate based on refusal,
  citation, and ground-truth token-overlap checks.

`hallucination_rate` is not an absolute truth verifier. It is an MVP proxy for
obvious local failures, such as required refusal not happening, required
citations missing, or very low overlap with a reference answer.

## Report Output

Run:

```powershell
.\.venv\Scripts\python.exe -m evalops.runner --dataset datasets\smoke_eval.jsonl --output reports\latest_report.md
```

The Markdown report includes:

- `Summary`
- `Metric details`
- `Failed cases`
- `Observations`
- `Next actions`

Generated reports under `reports/` are local artifacts by default. A tracked
sample report is available at `docs/sample_report.md`.

## CI

`.github/workflows/ci.yml` installs `requirements.txt` with Python 3.12 and runs:

```powershell
python -m ruff check .
python -m pytest -q
```

## Current Limitations

- `hallucination_rate` is a rule-based proxy, not absolute truth verification.
- No dashboard.
- No cloud deployment.
- No semantic judge or LLM-as-a-judge.
- No async or concurrent evaluation path.
- The smoke dataset is intentionally small and meant for reproducible checks, not
  benchmark claims.

## Future Work

- Add an embedding-based grader after the deterministic MVP is stable.
- Add trace ingestion for richer Agent execution analysis.
- Add a dashboard only after the core evaluation/report loop remains stable.
