import ast
import operator
from typing import Any

import httpx
from pydantic import BaseModel, Field

from app.tools.base import BaseTool

ALLOWED_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}

ALLOWED_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _eval_node(node: ast.AST) -> int | float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    elif isinstance(node, ast.BinOp) and type(node.op) in ALLOWED_BIN_OPS:
        return ALLOWED_BIN_OPS[type(node.op)](
            _eval_node(node.left), _eval_node(node.right)
        )
    elif isinstance(node, ast.UnaryOp) and type(node.op) in ALLOWED_UNARY_OPS:
        return ALLOWED_UNARY_OPS[type(node.op)](_eval_node(node.operand))
    else:
        raise ValueError(f"Unsupported expression node: {type(node).__name__}")


class CalculatorArgs(BaseModel):
    expression: str = Field(
        description="A mathematical expression to evaluate, e.g. '2 + 2 * 3' or '(10 - 4) / 2'."
    )


class CalculatorTool(BaseTool):
    name = "calculator"
    description = "Evaluates arithmetic expressions safely. Use this tool whenever you need to perform mathematical calculations."
    args_schema = CalculatorArgs

    async def run(self, expression: str) -> str:
        tree = ast.parse(expression, mode="eval")
        result = _eval_node(tree.body)
        return str(result)


class HttpGetArgs(BaseModel):
    url: str = Field(
        description="The full URL to send the GET request to, including the scheme (e.g. 'https://api.example.com/data')."
    )
    params: dict[str, str] | None = Field(
        default=None,
        description="Optional dictionary of query parameters to include in the URL.",
    )


class HttpGetTool(BaseTool):
    name = "http_get"
    description = "Performs an asynchronous HTTP GET request to fetch data from a given URL. Use this tool when you need to retrieve live information or API responses from the web."
    args_schema = HttpGetArgs

    async def run(
        self, url: str, params: dict[str, str] | None = None
    ) -> dict[str, Any]:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            return {
                "status_code": response.status_code,
                "content": response.text[:2000],
            }