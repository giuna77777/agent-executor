# Agent Task Executor

A lightweight **Tool-Calling AI Agent** service built with **Python**, **FastAPI**, **Pydantic**, and **Docker**. Unlike a standard chatbot, the agent executes a multi-step reasoning loop: it decides when to invoke registered tools, validates arguments, executes them with timeouts and retries, and returns both the final answer and a full execution trace.

## Architecture

The service is organized into 4 clean layers:
1. **API Layer (`app/main.py`)** — FastAPI endpoints (`/health`, `/agent/run`) with Pydantic request validation.
2. **Orchestrator (`app/agent/orchestrator.py`)** — Multi-step tool-calling loop with a configurable `max_steps` limit and step tracing.
3. **LLM Client Wrapper (`app/agent/llm_client.py`)** — Async OpenAI API wrapper.
4. **Tool Registry & Executor (`app/tools/`)** — `BaseTool` abstraction with automatic OpenAI schema generation, safe execution, timeout, and retry handling.

### Built-in Tools
* **`calculator`** — Safely evaluates mathematical expressions using Python's `ast` module.
* **`http_get`** — Fetches data from public HTTP endpoints / APIs via `httpx`.

## Project Structure

```text
agent-executor/
├── app/
│   ├── agent/
│   │   ├── llm_client.py
│   │   └── orchestrator.py
│   ├── tools/
│   │   ├── base.py
│   │   ├── implementations.py
│   │   └── registry.py
│   ├── config.py
│   ├── main.py
│   └── schemas.py
├── tests/
├── .dockerignore
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── start.bat
```

## Setup & Usage

### 1. Environment Variables
Copy `.env.example` to `.env` and add your API key and model name:
```bash
cp .env.example .env
```
```env
OPENAI_API_KEY=your_api_key_here
CHAT_MODEL=gpt-4o-mini
```

### 2. Run Locally
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```
*(On Windows, you can simply double-click `start.bat`.)*

### 3. Run with Docker
```bash
docker build -t agent-executor .
docker run -p 8000:8000 --env-file .env agent-executor
```
Or with Docker Compose:
```bash
docker compose up --build
```

## API Example

Open **Swagger UI** at `http://127.0.0.1:8000/docs` and test `POST /agent/run`:

**Request:**
```json
{
  "prompt": "What is (125 * 4) + 320?"
}
```

**Response:**
```json
{
  "answer": "The result of (125 * 4) + 320 is 820.",
  "steps": [
    {
      "step": 1,
      "tool_name": "calculator",
      "arguments": { "expression": "(125 * 4) + 320" },
      "result": 820,
      "is_error": false
    }
  ]
}
```