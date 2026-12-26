from typing import Any
from pydantic import ValidationError
import asyncio
import httpx
from app.tools.base import BaseTool

class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}

    def register(self, tool: BaseTool) -> None:
        self._tools[tool.name] = tool

    def get_tool(self, name: str) -> BaseTool | None:
        return self._tools.get(name)

    def get_all_schemas(self) -> list[dict[str, Any]]:
        return [tool.to_openai_schema() for tool in self._tools.values()]

    async def execute(self, tool_name: str, raw_arguments: dict[str, Any], timeout: float) -> tuple[Any, bool]:
        tool = self.get_tool(tool_name)
        if tool is None:
            return (f"Tool '{tool_name}' not found.", True)

        try: 
            validated = tool.args_schema(**raw_arguments)
        except ValidationError as e:
            return (f"Invalid arguments for '{tool_name}': {e}", True)

        max_retries = 2
        for attempt in range(max_retries + 1):
            try:
                result = await asyncio.wait_for(tool.run(**validated.model_dump()), timeout=timeout)
                return (result, False)
            except (asyncio.TimeoutError, httpx.RequestError) as e:
                if attempt < max_retries:
                    await asyncio.sleep(0.5 * (2 ** attempt))
                    continue
                return (
                    f"Tool '{tool_name}' failed after {max_retries + 1} attempts: {e}",
                    True,
                )
            except Exception as e:
                return (f"Error executing '{tool_name}': {e}", True)