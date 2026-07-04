# AgentEvalOps

AgentEvalOps 是一个本地优先的 Day1 MVP，用于验证 pasted-text-1 场景下的最小 Agent 评测闭环：健康检查、评测样例加载、本地 mock 响应、runner 执行和 Markdown 报告生成。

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

## 目录结构

```text
F:\AgentEvalOps
├── app\
│   └── main.py              # FastAPI app and /healthz
├── evalops\
│   ├── client.py            # LocalMockClient and Day2 HTTP client adapter
│   ├── graders.py           # Day3 deterministic route/tool graders
│   ├── loader.py            # JSONL loader
│   ├── models.py            # Pydantic models
│   ├── report.py            # Markdown report writer
│   └── runner.py            # Minimal eval runner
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

- 仅使用本地 mock：`LocalMockClient` 不调用外部服务。
- 无外部云服务：不依赖云端 LLM、数据库或队列。
- 无真实 Agent 接口：当前 runner 只验证最小数据流和报告生成。
- Day1 样例数量很小，指标只用于 MVP 闭环验证。

## 建议 git 首次提交命令

```powershell
git status
git add .gitignore README.md app evalops evals reports/.gitkeep tests pyproject.toml requirements.txt
git commit -m "Day1 MVP: add local evalops loop"
```
