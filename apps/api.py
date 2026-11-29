import json
import re
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from graph import graph

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="Meeting Summary Agent")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class SummarizeRequest(BaseModel):
    transcript: str = Field(..., min_length=1)
    request: str = "Summarize the meeting"


class SummarizeResponse(BaseModel):
    text: str
    data: dict | None = None


def _parse_json(raw: str) -> dict | None:
    """Parse the aggregator output, tolerating ```json fences."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None


def _to_text(data: dict) -> str:
    output = data.get("final_aggregated_output", data)
    parts = []
    if output.get("summary"):
        parts.append(f"SUMMARY\n{output['summary']}")
    if output.get("sentiment"):
        parts.append(f"SENTIMENT\n{output['sentiment']}")
    items = output.get("action_items")
    if items:
        lines = ["ACTION ITEMS"]
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict):
                    lines.append(f"• {item.get('person', 'Unknown')}: {item.get('action', '')}")
                else:
                    lines.append(f"• {item}")
        else:
            lines.append(str(items))
        parts.append("\n".join(lines))
    return "\n\n".join(parts) if parts else json.dumps(data, indent=2)


@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/summarize", response_model=SummarizeResponse)
async def summarize(req: SummarizeRequest):
    try:
        final = await run_in_threadpool(
            graph.invoke,
            {"user_input": req.request.strip(), "transcript": req.transcript.strip()},
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"LLM call failed: {exc}") from exc

    raw = str(final.get("final_response", ""))
    data = _parse_json(raw)
    return SummarizeResponse(text=_to_text(data) if data else raw, data=data)
