# AgentEvalOps Codex Rules

## Project Scope

AgentEvalOps is a local-first Agent evaluation framework. It evaluates compatible
Agent services and produces deterministic metrics plus Markdown reports.

## Core Modules

- `evalops/client.py`: HTTP client and raw-response writing.
- `evalops/graders.py`: deterministic case/response graders.
- `evalops/metrics.py`: aggregate detailed records into metrics.
- `evalops/report.py`: render Markdown reports.
- `evalops/runner.py`: orchestrate dataset loading, evaluation, metrics, and reports.

## Do Not Add Without Explicit Request

- Dashboard.
- Docker.
- Cloud deployment.
- New metrics.
- Semantic judge or LLM-as-a-judge.
- Async or concurrency support.
- External network calls in tests.

## Testing Rules

- Use pytest.
- Keep tests small and deterministic.
- Do not call real external services in tests.
- Prefer local fixtures, temporary files, and injected fake sessions.

## Style Rules

- Keep functions small and focused.
- Preserve public function signatures unless a test or explicit task requires a change.
- Update `README.md` when user-facing commands change.
- Keep generated reports and caches out of source control unless explicitly requested.

## Verification Commands

```powershell
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
```
