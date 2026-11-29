## Prerequisites

- Python 3.12
- OpenAI API Key ([Get one here](https://platform.openai.com/api-keys))
- Windows PowerShell or Git Bash (for commands below)

## Quick Start

### Local

1. Navigate to Project root folder.
2. Create virtual environment: `python -m venv venv`
3. Activate virtual environment: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (macOS/Linux)
4. Install dependencies: `pip install -r requirements.txt`
5. Setup environment variables: `cp .env.example .env` and set `OPENAI_API_KEY`
6. Start the web app: `cd apps && uvicorn api:app --reload`
7. Open http://localhost:8000, paste a transcript on the left, click **Summarize**.

CLI mode is still available: `cd apps && python main.py`

### Docker

```bash
docker build -t meeting-summary-agent .
docker run --rm -p 8000:8000 --env-file .env meeting-summary-agent
```

### API

`POST /api/summarize` with `{"transcript": "...", "request": "Summarize the meeting"}` returns `{"text": "...", "data": {...}}`.
`GET /health` returns `{"status": "ok"}`.

## Features

- **Summary** – condenses the meeting transcript into a concise summary.
- **Action items** – extracts action items/next steps from the transcript.
- **Summary + action items** – returns both in a single response.
- **Sentiment analysis** – analyzes the overall tone/sentiment of the meeting.
- Intent-based routing: a supervisor agent inspects the user's request and dispatches it to the right agent (or asks for clarification if the intent is unclear).

## Project Structure

```text
agentic-ai-meeting-summary-agent/
├── .env.example
├── Dockerfile
├── README.md
├── requirements.txt
└── apps/
    ├── api.py              # FastAPI app (UI + /api/summarize)
    ├── static/index.html   # Transcript → summary web UI
    ├── agents/
    ├── llm/llm_call.py     # OpenAI wrapper (default model: gpt-5-mini)
    ├── supervisor/
    ├── formatter.py
    ├── graph.py
    ├── main.py             # CLI entry point
    └── transcript.txt
```

- **`agents/`** – task agents: `summary_agent.py` (summarization), `action_agent.py` (action items), `sentiment_agent.py` (sentiment analysis).
- **`llm/llm_call.py`** – thin wrapper around the OpenAI chat model used by all agents.
- **`supervisor/orchestrator.py`** – determines user intent and routes to the right agent(s).
- **`supervisor/aggregator.py`** – combines agent output into the final response.
- **`supervisor/state.py`** – shared LangGraph state definition.
- **`graph.py`** – wires the orchestrator, agents, and aggregator into a LangGraph workflow.
- **`formatter.py`** – formats the final response for console output.
- **`main.py`** – CLI entry point; loads the transcript and runs the graph.
- **`apps/api.py`** – FastAPI server exposing the web UI and `/api/summarize`.
- **`.env.example`** – environment variable template.
- **`requirements.txt`** – Python dependencies.
- **`transcript.txt`** – sample input data.

## Working example

![Alt text for the image](Screenshot1.png)

## License

[MIT](./LICENSE) License © 2026-PRESENT [Parth Kansara](https://github.com/kparth01)

cd /Users/parthkansara/Projects/AIProjects/agentic-ai-meeting-summary-agent
docker compose up -d --build

docker compose down
