import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import SessionLocal, get_db
from app.models import ExpandedTitle
from app.routers.profile import get_or_create_profile
from app.schemas import ExpandedTitleOut
from app.services.claude_service import parse_titles_json, stream_title_expansion
from app.services.scraper_service import run_search

router = APIRouter(prefix="/search", tags=["search"])


@router.get("/expanded-titles", response_model=list[ExpandedTitleOut])
def list_expanded_titles(db: Session = Depends(get_db)):
    return db.query(ExpandedTitle).all()


@router.get("/expand-titles/stream")
async def expand_titles_stream(db: Session = Depends(get_db)):
    """SSE endpoint: streams Claude's title-expansion response token-by-token,
    then persists the parsed result to the expanded_titles table."""
    profile = get_or_create_profile(db)
    seed_titles = profile.target_titles or []

    async def event_stream():
        if not seed_titles:
            yield f"event: error\ndata: {json.dumps({'message': 'No target job titles configured in Settings.'})}\n\n"
            return

        chunks: list[str] = []
        try:
            async for chunk in stream_title_expansion(seed_titles):
                chunks.append(chunk)
                yield f"event: chunk\ndata: {json.dumps({'text': chunk})}\n\n"
        except Exception as exc:  # noqa: BLE001
            yield f"event: error\ndata: {json.dumps({'message': str(exc)})}\n\n"
            return

        expanded = parse_titles_json("".join(chunks))

        write_db = SessionLocal()
        try:
            write_db.query(ExpandedTitle).delete()
            for seed in seed_titles:
                for title in expanded:
                    write_db.add(ExpandedTitle(seed_title=seed, expanded_title=title))
            write_db.commit()
        finally:
            write_db.close()

        yield f"event: done\ndata: {json.dumps({'titles': expanded})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/run")
async def run_search_stream(force_refresh: bool = False):
    """SSE endpoint: runs the full scraper orchestrator, streaming per-board progress."""

    async def event_stream():
        db = SessionLocal()
        try:
            async for event in run_search(db, force_refresh=force_refresh):
                yield f"event: progress\ndata: {json.dumps(event)}\n\n"
            yield "event: complete\ndata: {}\n\n"
        finally:
            db.close()

    return StreamingResponse(event_stream(), media_type="text/event-stream")
