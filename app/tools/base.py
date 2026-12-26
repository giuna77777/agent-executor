from abc import ABC, abstractmethod
from typing import Any
from pydantic import BaseModel

class BaseTool(ABC):
    name: str
    description: str
    args_schema: type[BaseModel]

    @abstractmethod
    async def run(self, **kwargs: Any) -> Any:
        pass

    def to_openai_schema(self) -> dict[str, Any]:
        schema = self.args_schema.model_json_schema()

        schema.pop("title", None)

        tool_schema = {
            "type": "function",
            "function":{    
                "name": self.name,
                "description": self.description,
                "parameters": schema
            },
        }
        return tool_schema