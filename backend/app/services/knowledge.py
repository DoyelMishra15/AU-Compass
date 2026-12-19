from datetime import datetime, timezone
import hashlib
import re
from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from ..models import AppState, Chunk, Document, DocumentVersion, IndexGeneration
from .embeddings import make_embedder
from .parsing import chunk_text

DEMO_DOCS = [
    {
        "url": "demo://au-compass/synthetic/savings-alpha-en",
        "title": "Synthetic demo: Savings Account Alpha (English)",
        "text": "SYNTHETIC DEMONSTRATION CONTENT ONLY. The fictional Demo Savings Account Alpha has a sample monthly service charge of 2 demo credits. This made-up value is for software testing only and is not an AU Bank product, fee, rate or policy. Customers must check the bank's approved schedule of charges for actual terms.",
        "metadata": {"content_language": "en", "source_type": "synthetic_demo", "status": "current", "product_family": "demo_savings", "product_variant": "alpha", "customer_cohort": "demo_only", "effective_from": "2026-01-01", "facts": {"monthly_service_charge": "2 demo credits"}, "metadata_confidence": "synthetic_fixture"},
    },
    {
        "url": "demo://au-compass/synthetic/savings-beta-en",
        "title": "Synthetic demo: Savings Account Beta (English)",
        "text": "SYNTHETIC DEMONSTRATION CONTENT ONLY. The fictional Demo Savings Account Beta has a sample monthly service charge of 3 demo credits. This made-up value is for software testing only and is not an AU Bank product, fee, rate or policy. Customers must check the bank's approved schedule of charges for actual terms.",
        "metadata": {"content_language": "en", "source_type": "synthetic_demo", "status": "current", "product_family": "demo_savings", "product_variant": "beta", "customer_cohort": "demo_only", "effective_from": "2026-01-01", "facts": {"monthly_service_charge": "3 demo credits"}, "metadata_confidence": "synthetic_fixture"},
    },
    {
        "url": "demo://au-compass/synthetic/savings-alpha-hi",
        "title": "Synthetic demo: बचत खाता अल्फा (Hindi)",
        "text": "केवल सॉफ्टवेयर परीक्षण के लिए काल्पनिक उदाहरण। डेमो बचत खाता अल्फा का नमूना मासिक सेवा शुल्क 2 डेमो क्रेडिट है। यह वास्तविक AU Bank उत्पाद, शुल्क, दर या नीति नहीं है। वास्तविक जानकारी के लिए बैंक की स्वीकृत शुल्क-सूची देखें।",
        "metadata": {"content_language": "hi", "source_type": "synthetic_demo", "status": "current", "product_family": "demo_savings", "product_variant": "alpha", "customer_cohort": "demo_only", "effective_from": "2026-01-01", "facts": {"monthly_service_charge": "2 demo credits"}, "metadata_confidence": "synthetic_fixture"},
    },
    {
        "url": "demo://au-compass/synthetic/savings-alpha-hinglish",
        "title": "Synthetic demo: Savings Account Alpha (Hinglish)",
        "text": "Yeh sirf synthetic demo content hai. Fictional Demo Savings Account Alpha ka sample monthly service charge 2 demo credits hai. Yeh real AU Bank product, fee, rate ya policy nahi hai. Actual terms ke liye bank ki approved schedule of charges check karein.",
        "metadata": {"content_language": "hinglish", "source_type": "synthetic_demo", "status": "current", "product_family": "demo_savings", "product_variant": "alpha", "customer_cohort": "demo_only", "effective_from": "2026-01-01", "facts": {"monthly_service_charge": "2 demo credits"}, "metadata_confidence": "synthetic_fixture"},
    },
    {
        "url": "demo://au-compass/synthetic/document-checklist-en",
        "title": "Synthetic demo: Example document checklist",
        "text": "SYNTHETIC DEMONSTRATION CONTENT ONLY. A fictional sample account-opening checklist contains proof of identity and proof of address. It is not an AU Bank requirement or policy. The official checklist must be retrieved from an approved AU Bank page before a real customer is advised.",
        "metadata": {"content_language": "en", "source_type": "synthetic_demo", "status": "current", "product_family": "demo_account_opening", "product_variant": "sample", "customer_cohort": "demo_only", "facts": {"document_types": "proof of identity; proof of address"}, "metadata_confidence": "synthetic_fixture"},
    },
    {
        "url": "demo://au-compass/synthetic/marked-document",
        "title": "Synthetic demo: Marked-discontinued applicability case",
        "text": "SYNTHETIC TEST FIXTURE. A test document contains the marker 'discontinued for incremental sourcing'. The marker alone does not establish whether its terms apply to existing customers. Keep the document labelled and ask the bank to confirm applicability; do not discard it or assume either way.",
        "metadata": {"content_language": "en", "source_type": "synthetic_demo", "status": "marked_discontinued", "product_family": "demo_legacy", "product_variant": "legacy", "customer_cohort": "unknown", "facts": {}, "metadata_confidence": "synthetic_fixture"},
    },
]


def _app_state(db: Session) -> AppState:
    state = db.get(AppState, 1)
    if not state:
        state = AppState(id=1, current_generation_id=None, config_version=1)
        db.add(state)
        db.flush()
    return state


def ensure_initial_generation(db: Session) -> int:
    state = _app_state(db)
    if state.current_generation_id:
        return state.current_generation_id
    generation = IndexGeneration(status="building", note="Initial local index")
    db.add(generation)
    db.flush()
    generation.status = "active"
    generation.activated_at = datetime.now(timezone.utc)
    state.current_generation_id = generation.id
    db.flush()
    return generation.id


def create_generation(db: Session, note: str) -> IndexGeneration:
    state = _app_state(db)
    generation = IndexGeneration(status="building", note=note, previous_id=state.current_generation_id)
    db.add(generation)
    db.flush()
    if state.current_generation_id:
        old_chunks = db.scalars(select(Chunk).where(Chunk.generation_id == state.current_generation_id)).all()
        for old in old_chunks:
            db.add(Chunk(document_id=old.document_id, version_id=old.version_id, generation_id=generation.id,
                         chunk_index=old.chunk_index, content=old.content, embedding=old.embedding,
                         token_count=old.token_count))
    db.flush()
    return generation


def _sync_active_documents(db: Session, generation_id: int) -> None:
    active_ids = set(db.scalars(select(Chunk.document_id).where(Chunk.generation_id == generation_id)).all())
    for document in db.scalars(select(Document)).all():
        document.is_active = document.id in active_ids


def promote_generation(db: Session, generation: IndexGeneration) -> None:
    state = _app_state(db)
    previous = state.current_generation_id
    if previous:
        old = db.get(IndexGeneration, previous)
        if old:
            old.status = "archived"
    generation.status = "active"
    generation.activated_at = datetime.now(timezone.utc)
    state.current_generation_id = generation.id
    _sync_active_documents(db, generation.id)
    db.flush()


def rollback_generation(db: Session, generation_id: int) -> bool:
    generation = db.get(IndexGeneration, generation_id)
    if not generation or generation.status not in ("archived", "active"):
        return False
    state = _app_state(db)
    current = db.get(IndexGeneration, state.current_generation_id) if state.current_generation_id else None
    if current:
        current.status = "archived"
    generation.status = "active"
    generation.activated_at = datetime.now(timezone.utc)
    state.current_generation_id = generation.id
    _sync_active_documents(db, generation.id)
    db.flush()
    return True


def retire_document(db: Session, document_id: int, reason: str = "Retired by administrator") -> int | None:
    """Remove a source from the current index while preserving rollback history."""
    document = db.get(Document, document_id)
    state = _app_state(db)
    if not document or not state.current_generation_id:
        return None
    generation = create_generation(db, f"Retire document {document_id}: {reason[:180]}")
    db.execute(delete(Chunk).where(Chunk.document_id == document_id, Chunk.generation_id == generation.id))
    promote_generation(db, generation)
    return generation.id


def add_document(db: Session, *, url: str, title: str, text: str, metadata: dict | None = None,
                 source_type: str = "web_page", is_synthetic: bool = False,
                 generation: IndexGeneration | None = None, etag: str | None = None,
                 last_modified: str | None = None, embedding_provider: str = "hashing",
                 embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2") -> tuple[Document, int, str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    content_hash = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
    document = db.scalar(select(Document).where(Document.canonical_url == url))
    if document:
        latest = db.scalar(select(DocumentVersion).where(DocumentVersion.document_id == document.id).order_by(DocumentVersion.version.desc()))
        if latest and latest.content_hash == content_hash:
            return document, 0, "unchanged"
    else:
        # Exact content duplicates are not indexed twice. The canonical source remains the first source encountered.
        duplicate = db.scalar(select(DocumentVersion).where(DocumentVersion.content_hash == content_hash))
        if duplicate:
            return db.get(Document, duplicate.document_id), 0, "duplicate"
        document = Document(canonical_url=url, current_version=0, is_active=True)
        db.add(document)
        db.flush()
    if generation is None:
        gen_id = ensure_initial_generation(db)
        generation = db.get(IndexGeneration, gen_id)
    # Remove the cloned old version's chunks for this document only in the new generation.
    db.execute(delete(Chunk).where(Chunk.document_id == document.id, Chunk.generation_id == generation.id))
    version_number = document.current_version + 1
    version = DocumentVersion(document_id=document.id, version=version_number, title=title,
                              source_type=source_type, language=(metadata or {}).get("content_language", "unknown"), content_text=cleaned,
                              content_hash=content_hash, metadata_json=metadata or {}, etag=etag,
                              last_modified=last_modified, is_synthetic=is_synthetic)
    db.add(version)
    db.flush()
    document.current_version = version_number
    document.is_active = True
    chunks = chunk_text(cleaned)
    embedder = make_embedder(embedding_provider, embedding_model)
    vectors = embedder.encode(chunks)
    for index, chunk in enumerate(chunks):
        db.add(Chunk(document_id=document.id, version_id=version.id, generation_id=generation.id,
                     chunk_index=index, content=chunk, embedding=vectors[index],
                     token_count=len(re.findall(r"\w+", chunk))))
    db.flush()
    return document, len(chunks), "indexed"


def seed_demo_data(db: Session, enabled: bool = True, embedding_provider: str = "hashing", embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2") -> int:
    if not enabled:
        return ensure_initial_generation(db)
    generation_id = ensure_initial_generation(db)
    existing = db.scalar(select(Document.id).where(Document.canonical_url.like("demo://%")))
    if existing:
        # Backfill language metadata for demo records already in the local database.
        for item in DEMO_DOCS:
            document = db.scalar(
                select(Document).where(Document.canonical_url == item["url"])
            )
            if not document:
                continue

            version = db.scalar(
                select(DocumentVersion)
                .where(DocumentVersion.document_id == document.id)
                .order_by(DocumentVersion.version.desc())
                .limit(1)
            )
            if version:
                metadata = dict(version.metadata_json or {})
                metadata["content_language"] = item["metadata"]["content_language"]
                version.metadata_json = metadata
                version.language = item["metadata"]["content_language"]

        db.flush()
        return generation_id
    generation = db.get(IndexGeneration, generation_id)
    for item in DEMO_DOCS:
        add_document(db, url=item["url"], title=item["title"], text=item["text"],
                     metadata=item["metadata"], source_type="synthetic_demo", is_synthetic=True,
                     generation=generation, embedding_provider=embedding_provider, embedding_model=embedding_model)
    promote_generation(db, generation)
    return generation.id
