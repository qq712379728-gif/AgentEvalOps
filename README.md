# AgentEvalOps

AgentEvalOps 是一个本地优先的 Agent evaluation framework，用于评测暴露
`POST /chat` 的 Agent 服务。当前默认 runner 使用本地 mock 便于离线复现；
HTTP client 与 `run_dataset()` 保留了对外部 Agent 服务的评测边界。

## Project goal

AgentEvalOps 聚焦一个可审计、可测试的最小 Agent 评测闭环：

- 读取 JSONL eval cases。
- 调用本地 mock 或兼容 `POST /chat` 的 Agent 服务。
- 产出 per-case detail records。
- 聚合四个核心指标：
  `route_accuracy`、`tool_success_rate`、`citation_accuracy`、`hallucination_rate`。
- 渲染 GitHub-friendly Markdown 报告。

## Quickstart

```powershell
python -m pip install -r requirements.txt
python -m pytest -q
python -m ruff check .
python -m evalops.runner
```

## Report output

默认运行：

```powershell
python -m evalops.runner
```

会写入：

```text
reports/latest_report.md
```

报告包含：

- `Summary`：总样本数与四个核心指标。
- `Metric details`：指标定义与限制。
- `Failed cases`：失败样本、失败检查项和原因。
- `Observations`：基于指标的规则化观察。
- `Next actions`：基于失败类型的下一步建议。

## CI

`.github/workflows/ci.yml` 在 GitHub 上运行最小 Python 检查：

- `python -m ruff check .`
- `python -m pytest -q`

## Scope limits

当前 Day6 范围不包含：

- Dashboard
- cloud deployment
- LLM-as-a-judge
- semantic embedding judge
- async/concurrent evaluation

## Day1 已完成功能

- FastAPI `/healthz` 健康检查。
- Pydantic 数据模型：`EvalCase`、`AgentResponse`、`EvalRunSummary`。
- JSONL loader：读取并校验 `evals/sample_eval.jsonl`。
- `LocalMockClient`：本地 mock Agent 响应。
- 最小 eval runner：执行样例、计算通过数、写出报告。
- Markdown report：默认生成 `reports/latest_report.md`。
- pytest/ruff 基础校验入口。

## Day2 HTTP Client 契约

Day2 只固定 HTTP client 边界，不扩展 runner、grader、metrics 或报告逻辑。

- `evalops.client.post_chat(base_url, payload, session=None, timeout=(3.0, 30.0))`
  调用 `POST {base_url}/chat`，发送 `payload` 作为 JSON，支持注入已有 session，
  支持 timeout，并返回解析后的 JSON `dict`。如果目标服务需要 `session_id`，
  可由调用方放入 `payload`；如果目标服务需要固定 headers，可由调用方预先配置
  注入的 session。
- `evalops.client.save_raw_response(path, record)` 以 JSONL append 模式保存原始响应记录，
  自动创建父目录，供后续评测追踪使用。
- `AgentClientError` 表示 HTTP 或 request 层错误。
- `AgentResponseJSONError` 表示响应体不是合法 JSON。
- client 测试使用 dummy session，不依赖真实网络。

Day2 不实现：runner、grader、metrics、Markdown report、dashboard、CI、async client、
真实外部 Agent 集成或真实网络测试。

## Day3 Grader 契约

Day3 只新增两个确定性、规则型 grader，代码位置为 `evalops/graders.py`：

- `grade_route(case, resp) -> dict`
- `grade_tool(case, resp) -> dict`

两个 grader 的返回格式固定为：

```python
{
    "passed": bool,
    "score": float,
    "reason": str,
}
```

`grade_route` 规则：

- `expected_route is None` 时默认通过。
- 否则使用 strict equality 判断 `case.expected_route` 是否等于 `resp.route`。

`grade_tool` 规则：

- `expected_tool is None` 时默认通过。
- 否则判断 `expected_tool` 是否出现在 `resp.tools_used` 中。
- `tools_used` 支持 `list`、`tuple`、`set`、单个字符串和 `None`。

Day3 测试位于 `tests/test_graders.py`，使用 `pytest.fixture` 构造 `make_case` /
`make_resp`，使用 `pytest.mark.parametrize` 覆盖 route/tool 的成功、失败、
默认通过、字符串 `tools_used`、`None` `tools_used` 和 dict 输入兼容。测试不发起真实网络请求。

Day3 不新增或实现：

- `hallucination_rate`
- `citation_accuracy`
- runner
- metrics 聚合
- Markdown report
- dashboard
- CI

## Day4 Grader 契约

Day4 在 Day3 基础上补齐两个确定性、规则型 grader，并新增一个本地文本重合工具：

- `grade_route(case, resp) -> dict`
- `grade_tool(case, resp) -> dict`
- `grade_citation(case, resp) -> dict`
- `grade_hallucination(case, resp) -> dict`
- `token_overlap_ratio(text1, text2) -> float`

四个 grader 的返回格式保持一致：

```python
{
    "passed": bool,
    "score": float,
    "reason": str,
}
```

`grade_citation` 规则：

- `case.must_have_citation is False`、`None` 或字段缺失时默认通过。
- `case.must_have_citation is True` 时，只有 `resp.citations` 非空才通过。
- 失败原因使用可读字符串，例如 `missing citation`。

`grade_hallucination` 是 Day4 MVP 的 `rule-based proxy metric`，不是完整的事实真值器或语义事实校验器。它用于在 7 天本地项目中定位可解释、可测试的失败模式，而不是证明回答在开放世界中绝对正确。

当前 `grade_hallucination` 检测三类失败：

1. `case.should_refuse is True` 但 `resp.refused is False`。
2. `case.must_have_citation is True` 但 `resp.citations` 为空。
3. `case.ground_truth_answer` 存在，但 `resp.answer` 与参考答案的 whitespace token overlap 低于 `0.2`。

`token_overlap_ratio` 只做本地确定性文本重合计算：小写、按空白切分、忽略空 token，并返回回答与参考答案 token 集合的交集占参考答案 token 集合的比例。它的优点是可解释、可复现、无需外部依赖；限制是不能理解同义改写、语义等价或真实事实正确性。

Day4 仍然不实现：

- runner
- metrics 聚合
- Markdown report 生成
- dashboard
- GitHub Actions
- CI
- 外部 LLM judge
- embedding semantic grader
- async
- 真实外部 API 调用

## 目录结构

```text
F:\AgentEvalOps
├── app\
│   └── main.py              # FastAPI app and /healthz
├── evalops\
│   ├── client.py            # LocalMockClient and Day2 HTTP client adapter
│   ├── graders.py           # Deterministic route/tool/citation/hallucination graders
│   ├── loader.py            # JSONL loader
│   ├── models.py            # Pydantic models
│   ├── report.py            # Markdown report writer
│   ├── runner.py            # Minimal eval runner
│   └── utils.py             # Token overlap utility for rule-based grader checks
├── evals\
│   └── sample_eval.jsonl    # Day1 sample eval case
├── tests\                   # pytest smoke tests
├── reports\                 # Generated reports, created by runner
├── pyproject.toml
└── requirements.txt
```

## 环境准备

- Python 3.11+
- PowerShell

建议使用项目本地虚拟环境：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## 安装命令

```powershell
python -m pip install -r requirements.txt
```

## 运行 FastAPI healthz

启动服务：

```powershell
python -m uvicorn app.main:app --reload
```

在另一个 PowerShell 窗口验证：

```powershell
Invoke-RestMethod http://127.0.0.1:8000/healthz
```

预期返回：

```json
{
  "status": "ok",
  "service": "agent-evalops"
}
```

## 运行 pytest/ruff

```powershell
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

## 运行最小 eval runner

默认读取 `evals/sample_eval.jsonl`，并生成 `reports/latest_report.md`：

```powershell
python -m evalops.runner
```

预期输出包含：

```text
Wrote report: reports\latest_report.md
```

## 当前限制

- 默认 `python -m evalops.runner` 使用本地 mock，便于离线复现。
- 对外部 Agent 服务的边界是 `POST /chat`，通过 `post_chat()` / `run_dataset()` 使用。
- 无外部云服务：不依赖云端 LLM、数据库或队列。
- 无 Dashboard、部署、LLM judge、semantic embedding judge 或 async/concurrent evaluation。
- 当前样例数量很小，指标用于本地 MVP 闭环验证和报告展示。

## 建议 git 首次提交命令

```powershell
git status
git add .gitignore README.md app evalops evals reports/.gitkeep tests pyproject.toml requirements.txt
git commit -m "Day1 MVP: add local evalops loop"
```
