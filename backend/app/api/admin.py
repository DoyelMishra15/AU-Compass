import hashlib
import hmac
import json
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Header, HTTPException, UploadFile, File, Form
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..config import get_settings
from ..db import get_db
from ..models import AppState, AuditLog, Chunk, CrawlItem, CrawlRun, Document, DocumentVersion, IndexGeneration
from ..services.crawler import AllowListPolicy, Crawler
from ..services.knowledge import create_generation, promote_generation, add_document, rollback_generation, retire_document
from ..services.parsing import parse_response

router = APIRouter(prefix="/v1/admin", tags=["admin"])


def require_admin(authorization: str | None = Header(default=None)):
    expected = get_settings().admin_api_token
    if not expected:
        raise HTTPException(status_code=503, detail="Admin API is disabled. Set ADMIN_API_TOKEN in .env first.")
    supplied = authorization.removeprefix("Bearer ") if authorization else ""
    if not hmac.compare_digest(supplied, expected):
        raise HTTPException(status_code=401, detail="Invalid admin token")
    return "local-admin"


def _audit(db: Session, actor: str, action: str, details: dict):
    db.add(AuditLog(actor=actor, action=action, details_json=details))

@router.get("/status", dependencies=[Depends(require_admin)])
def admin_status(db: Session = Depends(get_db)):
    state = db.get(AppState, 1)
    current_gen = state.current_generation_id if state else None
    recent_runs = db.scalars(select(CrawlRun).order_by(CrawlRun.id.desc()).limit(10)).all()
    latest_success = db.scalar(select(CrawlRun).where(CrawlRun.status == "success").order_by(CrawlRun.id.desc()).limit(1))
    documents = db.scalar(select(func.count(Document.id)).where(Document.is_active.is_(True))) or 0
    chunks = db.scalar(select(func.count(Chunk.id)).where(Chunk.generation_id == current_gen)) if current_gen else 0
    return {
        "current_generation_id": current_gen,
        "active_documents": documents,
        "active_chunks": chunks or 0,
        "last_successful_refresh": latest_success.completed_at.isoformat() if latest_success and latest_success.completed_at else None,
        "allowlist": AllowListPolicy(env_hosts=get_settings().host_allowlist).summary(),
        "recent_runs": [{"id": r.id, "status": r.status, "started_at": r.started_at.isoformat(),
                         "completed_at": r.completed_at.isoformat() if r.completed_at else None,
                         "discovered": r.discovered_count, "authorised": r.authorised_count,
                         "fetched": r.fetched_count, "indexed": r.indexed_count,
                         "held": r.held_count, "failures": r.failure_count} for r in recent_runs]
    }

@router.post("/refresh", dependencies=[Depends(require_admin)])
async def run_refresh(db: Session = Depends(get_db), actor: str = Depends(require_admin)):
    crawler = Crawler()
    result = await crawler.crawl(db)
    _audit(db, actor, "crawl.refresh", {k: result[k] for k in ("run_id", "status", "discovered", "authorised", "fetched", "indexed", "held", "failures")})
    db.commit()
    return result

@router.get("/sources", dependencies=[Depends(require_admin)])
def list_sources(db: Session = Depends(get_db)):
    docs = db.scalars(select(Document).order_by(Document.id.desc()).limit(100)).all()
    state = db.get(AppState, 1)
    generation_id = state.current_generation_id if state else None
    result = []
    for doc in docs:
        latest_version = db.scalar(select(DocumentVersion).where(DocumentVersion.document_id == doc.id).order_by(DocumentVersion.version.desc()).limit(1))
        indexed_version = None
        if generation_id:
            indexed_version = db.scalar(select(DocumentVersion).join(Chunk, Chunk.version_id == DocumentVersion.id).where(
                Chunk.document_id == doc.id, Chunk.generation_id == generation_id
            ).order_by(DocumentVersion.version.desc()).limit(1))
        version = indexed_version or latest_version
        if version:
            result.append({"id": doc.id, "url": doc.canonical_url, "title": version.title, "version": version.version,
                           "latest_version": latest_version.version if latest_version else version.version,
                           "source_type": version.source_type, "status": version.metadata_json.get("status", "unknown"),
                           "synthetic": version.is_synthetic, "content_hash": version.content_hash,
                           "active": indexed_version is not None, "updated_at": version.created_at.isoformat()})
    return {"sources": result}

@router.post("/sources/{document_id}/retire", dependencies=[Depends(require_admin)])
def retire_source(document_id: int, reason: str = "Retired by administrator",
                  db: Session = Depends(get_db), actor: str = Depends(require_admin)):
    generation_id = retire_document(db, document_id, reason)
    if generation_id is None:
        raise HTTPException(status_code=404, detail="Source not found or there is no active index generation")
    _audit(db, actor, "knowledge.source_retire", {"document_id": document_id, "reason": reason[:300], "generation_id": generation_id})
    db.commit()
    return {"status": "retired", "document_id": document_id, "current_generation_id": generation_id}

@router.get("/generations", dependencies=[Depends(require_admin)])
def list_generations(db: Session = Depends(get_db)):
    state = db.get(AppState, 1)
    generations = db.scalars(select(IndexGeneration).order_by(IndexGeneration.id.desc()).limit(20)).all()
    return {"current_generation_id": state.current_generation_id if state else None,
            "generations": [{"id": g.id, "status": g.status, "note": g.note,
                             "created_at": g.created_at.isoformat(),
                             "activated_at": g.activated_at.isoformat() if g.activated_at else None,
                             "previous_id": g.previous_id} for g in generations]}

@router.post("/rollback/{generation_id}", dependencies=[Depends(require_admin)])
def rollback(generation_id: int, db: Session = Depends(get_db), actor: str = Depends(require_admin)):
    if not rollback_generation(db, generation_id):
        raise HTTPException(status_code=404, detail="Generation not found or not available for rollback")
    _audit(db, actor, "index.rollback", {"generation_id": generation_id})
    db.commit()
    return {"status": "rolled_back", "current_generation_id": generation_id}

@router.post("/ingest", dependencies=[Depends(require_admin)])
async def ingest_file(file: UploadFile = File(...), source_authorised: bool = Form(False),
                      metadata_json: str = Form("{}"), db: Session = Depends(get_db),
                      actor: str = Depends(require_admin)):
    if not source_authorised:
        raise HTTPException(status_code=400, detail="Confirm that you have permission to use this source before ingestion.")
    settings = get_settings()
    raw = await file.read(settings.max_upload_bytes + 1)
    if len(raw) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="Upload is too large")
    content_type = file.content_type or ""
    filename = (file.filename or "source").lower()
    url = f"upload://{uuid.uuid4().hex}/{file.filename or 'source'}"
    try:
        if filename.endswith(".txt") or filename.endswith(".md"):
            text = raw.decode("utf-8")
            from ..services.parsing import ParsedDocument
            digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
            parsed = ParsedDocument(file.filename or "Uploaded text", text, "text", "unknown", {"status": "unknown", "source_type": "upload"}, digest)
        else:
            parsed = parse_response(raw, content_type, url)
        metadata = {**parsed.metadata, **json.loads(metadata_json or "{}"), "source_type": "authorised_upload"}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not parse upload: {type(exc).__name__}") from exc
    generation = create_generation(db, f"Authorised manual upload: {file.filename}")
    document, chunk_count, status = add_document(db, url=url, title=parsed.title, text=parsed.text,
        metadata=metadata, source_type="authorised_upload", is_synthetic=False, generation=generation)
    if status == "duplicate":
        generation.status = "discarded"
        raise HTTPException(status_code=409, detail="This content is already indexed under another source.")
    promote_generation(db, generation)
    _audit(db, actor, "knowledge.manual_ingest", {"document_id": document.id, "filename": file.filename, "chunks": chunk_count})
    db.commit()
    return {"document_id": document.id, "title": parsed.title, "indexed_chunks": chunk_count, "generation_id": generation.id}
