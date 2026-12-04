"""HTTP API around the pipeline, for n8n (or anything else) to call.

    POST /statements?file=harbour_2026Q3.csv   body: the statement file as is
    GET  /health

Run locally: ``uvicorn royalty.api:app --port 8000`` (or ``make api``).
"""

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request

from royalty import catalogue as catalogue_mod
from royalty import llm as llm_mod
from royalty.format_help import FormatHelper
from royalty.formats import UnknownFormat
from royalty.process import CATALOGUE, process_text
from royalty.title_help import TitleHelper

MAX_BYTES = 5 * 1024 * 1024  # a statement CSV is kilobytes; refuse anything absurd

app = FastAPI(title="royalty-statement-automation", version="0.1.0")
_catalogue = catalogue_mod.load(Path(os.environ.get("CATALOGUE_DIR", CATALOGUE)))
# LLM_PROVIDER=ollama: better suggestions for hard lines (B4). Default: rules only.
_llm = llm_mod.from_env()
_helper = TitleHelper(_llm, _catalogue) if _llm else None
_formats = FormatHelper(_llm) if _llm else None


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "works": len(_catalogue.works), "llm": _llm.name if _llm else None}


@app.post("/statements")
async def statements(request: Request, file: str = Query(min_length=1, max_length=200)) -> dict:
    body = await request.body()
    if len(body) > MAX_BYTES:
        raise HTTPException(413, "statement too large")
    try:
        text = body.decode("utf-8-sig")  # tolerate the BOM Excel adds
    except UnicodeDecodeError:
        raise HTTPException(415, "statement must be UTF-8 text") from None
    try:
        return process_text(text, Path(file).name, _catalogue, helper=_helper, formats=_formats)
    except UnknownFormat:
        # Rules only, or the LLM's proposal failed its checks: a person adds the format.
        raise HTTPException(422, "unknown statement format") from None
    except ValueError as e:
        raise HTTPException(422, f"could not read statement: {e}") from None
