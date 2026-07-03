from fastapi import FastAPI


app = FastAPI(title="AgentEvalOps")


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "service": "agent-evalops"}
