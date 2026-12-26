import json
from typing import Any

from app.agent.llm_client import LLMClient
from app.tools.registry import ToolRegistry


class AgentOrchestrator:
    def __init__(
        self,
        llm_client: LLMClient,
        tool_registry: ToolRegistry,
        max_steps: int = 5,
        tool_timeout: float = 10.0,
    ) -> None:
        self.llm_client = llm_client
        self.tool_registry = tool_registry
        self.max_steps = max_steps
        self.tool_timeout = tool_timeout

    async def run(self, user_prompt: str) -> dict[str, Any]:
        messages: list[dict[str, Any]] = [
            {
                "role": "system",
                "content": "You are a helpful assistant. Use the provided tools when needed.",
            },
            {"role": "user", "content": user_prompt},
        ]
        tools = self.tool_registry.get_all_schemas()
        steps_trace: list[dict[str, Any]] = []

        for step in range(self.max_steps):
            message = await self.llm_client.chat(messages=messages, tools=tools)

            if not message.tool_calls:
                return {
                    "answer": message.content or "",
                    "steps": steps_trace,
                }

            messages.append(message.model_dump(exclude_none=True))

            for tool_call in message.tool_calls:
                tool_name = tool_call.function.name
                raw_args: dict[str, Any] = {}

                try:
                    raw_args = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError as e:
                    result: Any = f"Invalid JSON arguments: {e}"
                    is_error = True
                else:
                    result, is_error = await self.tool_registry.execute(
                        tool_name, raw_args, timeout=self.tool_timeout
                    )

                steps_trace.append(
                    {
                        "step": step + 1,
                        "tool_name": tool_name,
                        "arguments": raw_args,
                        "result": result,
                        "is_error": is_error,
                    }
                )

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result),
                    }
                )

        return {
            "answer": "Max steps reached without a final answer.",
            "steps": steps_trace,
        }