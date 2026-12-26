from fastapi import FastAPI, HTTPException
from app.config import settings
from app.tools.registry import ToolRegistry
from app.tools.implementations import CalculatorTool, HttpGetTool
from app.agent.llm_client import LLMClient
from app.agent.orchestrator import AgentOrchestrator
from app.schemas import TaskRequest

app = FastAPI(title="Agent Task Executor")

registry = ToolRegistry()
registry.register(CalculatorTool())
registry.register(HttpGetTool())

llm_client = LLMClient(api_key=settings.openai_api_key, model=settings.chat_model)

orchestrator = AgentOrchestrator(llm_client=llm_client, tool_registry=registry)

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post("/agent/run")
async def run_agent(request: TaskRequest):
    try:
        result = await orchestrator.run(request.prompt)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))