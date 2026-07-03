from pydantic import BaseModel, Field


class EvalCase(BaseModel):
    id: str
    question: str
    expected_route: str
    expected_tools: list[str] = Field(default_factory=list)
    must_have_citation: bool = False


class AgentResponse(BaseModel):
    answer: str
    route: str
    tools_used: list[str] = Field(default_factory=list)
    citations: list[str] = Field(default_factory=list)


class EvalRunSummary(BaseModel):
    total_cases: int
    passed_cases: int
    report_path: str
