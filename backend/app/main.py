import asyncio
import logging
import threading
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from .config import get_settings, PROJECT_ROOT
from .db import init_db, SessionLocal, get_db
from .models import AuditLog
from .schemas import ChatRequest, ChatResponse
from .services.conversation import ConversationService
from .services.knowledge import seed_demo_data
from .services.crawler import Crawler
from .api.admin import router as admin_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("au_compass")
settings = get_settings()

class SimpleRateLimiter:
    """Single-process sliding-window limiter with bounded, thread-safe client state."""
    def __init__(self, limit: int, max_clients: int = 10_000):
        self.limit = max(1, int(limit))
        self.max_clients = max(100, int(max_clients))
        self.buckets: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        import time
        now = time.monotonic()
        with self._lock:
            points = [t for t in self.buckets.get(key, []) if now - t < 60]
            if len(points) >= self.limit:
                self.buckets[key] = points
                return False
            points.append(now)
            self.buckets[key] = points
            if len(self.buckets) > self.max_clients:
                oldest_keys = sorted(self.buckets, key=lambda client: self.buckets[client][-1] if self.buckets[client] else 0)
                for stale_key in oldest_keys[: max(1, len(self.buckets) - self.max_clients)]:
                    self.buckets.pop(stale_key, None)
            return True

limiter = SimpleRateLimiter(settings.rate_limit_per_minute)

async def scheduled_refresh_loop():
    # Schedule against monotonic deadlines so crawl duration does not extend the 24-hour interval.
    interval = 24 * 60 * 60
    next_run = asyncio.get_running_loop().time() + 5
    while True:
        await asyncio.sleep(max(0, next_run - asyncio.get_running_loop().time()))
        db = SessionLocal()
        try:
            result = await Crawler().crawl(db)
            db.add(AuditLog(actor="scheduler", action="crawl.scheduled", details_json=result))
            db.commit()
            logger.info("scheduled_refresh status=%s run_id=%s", result.get("status"), result.get("run_id"))
        except Exception as exc:
            db.rollback()
            logger.exception("scheduled_refresh_failed type=%s", type(exc).__name__)
        finally:
            db.close()
        next_run += interval

@asynccontextmanager
async def lifespan(app: FastAPI):
    data_dir = PROJECT_ROOT / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    init_db()
    db = SessionLocal()
    try:
        seed_demo_data(db, enabled=settings.demo_seed_enabled,
                       embedding_provider=settings.embedding_provider,
                       embedding_model=settings.embedding_model)
        db.commit()
    finally:
        db.close()
    task = asyncio.create_task(scheduled_refresh_loop()) if settings.crawl_scheduler_enabled else None
    yield
    if task:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass

app = FastAPI(title="AU Compass API", version="1.0.0", description="Evidence-first conversational banking information discovery prototype", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=False,
                   allow_methods=["GET", "POST", "OPTIONS"], allow_headers=["Authorization", "Content-Type"])
app.include_router(admin_router)
service = ConversationService(settings.embedding_provider, settings.embedding_model)

@app.middleware("http")
async def protect_chat_rate(request: Request, call_next):
    if request.url.path == "/v1/chat" and request.method == "POST":
        client = request.client.host if request.client else "unknown"
        if not limiter.allow(client):
            return JSONResponse(status_code=429, content={"detail": "Rate limit reached; retry shortly."})
    return await call_next(request)

@app.get("/", include_in_schema=False)
def root():
    return FileResponse(PROJECT_ROOT / "frontend" / "demo" / "index.html")

@app.get("/demo", include_in_schema=False)
def demo():
    return FileResponse(PROJECT_ROOT / "frontend" / "demo" / "index.html")

@app.get("/admin", include_in_schema=False)
def admin_page():
    return FileResponse(PROJECT_ROOT / "frontend" / "demo" / "admin.html")

app.mount("/widget", StaticFiles(directory=PROJECT_ROOT / "frontend" / "widget" / "dist"), name="widget")
app.mount("/assets", StaticFiles(directory=PROJECT_ROOT / "frontend" / "demo" / "assets"), name="assets")

@app.get("/health")
def health():
    return {"status": "ok", "environment": settings.environment, "crawl_scheduler_enabled": settings.crawl_scheduler_enabled}

@app.get("/v1/config")
def public_config():
    return {"product": settings.app_name, "api_version": "v1", "supported_languages": ["en", "hi", "hinglish"],
            "voice_input": "Browser Web Speech API when supported; transcript is editable before sending.",
            "demo_data": settings.demo_seed_enabled, "personal_advice": False, "transactions": False}

@app.post("/v1/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)):
    if len(request.message) > settings.max_request_chars:
        raise HTTPException(status_code=413, detail="Message is too long")
    try:
        result = service.respond(db, request)
        db.commit()
        return result
    except Exception as exc:
        db.rollback()
        logger.exception("chat_failed type=%s", type(exc).__name__)
        raise HTTPException(status_code=500, detail="The assistant could not complete this request. Please retry or use the official channel.") from exc

@app.get("/v1/sources")
def public_sources(db: Session = Depends(get_db)):
    from sqlalchemy import select
    from .models import AppState, Chunk, Document, DocumentVersion
    state = db.get(AppState, 1)
    if not state or not state.current_generation_id:
        return {"sources": []}
    rows = db.execute(select(Document, DocumentVersion).join(Chunk, Chunk.document_id == Document.id)
                      .join(DocumentVersion, Chunk.version_id == DocumentVersion.id)
                      .where(Chunk.generation_id == state.current_generation_id).distinct()).all()
    seen = set(); items = []
    for doc, version in rows:
        if doc.id in seen: continue
        seen.add(doc.id)
        items.append({"title": version.title, "url": doc.canonical_url, "synthetic": version.is_synthetic,
                      "source_type": version.source_type, "status": version.metadata_json.get("status", "unknown")})
    return {"sources": items}

@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("unhandled_exception path=%s type=%s", request.url.path, type(exc).__name__)
    return JSONResponse(status_code=500, content={"detail": "An internal error occurred."})
