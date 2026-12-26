from typing import Any, Literal
from pydantic import BaseModel, Field

class TaskRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    metadata: dict[str, Any] = Field(default_factory=dict)

class ToolExecutionStep(BaseModel):
    step_number: int
    tool_name: str
    arguments: dict[str, Any]
    output: Any
    is_error: bool
    latency_ms: float

class TaskResponse(BaseModel):
    trace_id: str
    status: Literal["completed", "max_iterations_reached", "failed"]
    final_answer: str | None = None
    steps: list[ToolExecutionStep] = Field(default_factor=list)
