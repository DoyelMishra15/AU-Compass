from sqlalchemy import select
from app.db import SessionLocal
from app.models import AppState, Chunk, Document, DocumentVersion
from app.services.knowledge import (
    add_document,
    create_generation,
    ensure_initial_generation,
    promote_generation,
    rollback_generation,
)


def test_document_versioning_deduplication_and_generation_rollback():
    db = SessionLocal()
    try:
        initial_generation_id = ensure_initial_generation(db)
        first_generation = create_generation(db, "first authorised fixture")
        doc, count, status = add_document(
            db,
            url="https://approved.example/fees",
            title="Fee document v1",
            text="Approved fixture content: sample fee is two tokens.",
            metadata={"status": "unknown", "facts": {"fee": "two tokens"}},
            generation=first_generation,
        )
        assert status == "indexed" and count >= 1
        promote_generation(db, first_generation)
        db.commit()
        doc_id = doc.id
        first_version_id = db.scalar(
            select(DocumentVersion.id).where(DocumentVersion.document_id == doc_id, DocumentVersion.version == 1)
        )

        second_generation = create_generation(db, "updated authorised fixture")
        updated_doc, updated_count, updated_status = add_document(
            db,
            url="https://approved.example/fees",
            title="Fee document v2",
            text="Approved fixture content: sample fee is three tokens.",
            metadata={"status": "unknown", "facts": {"fee": "three tokens"}},
            generation=second_generation,
        )
        assert updated_doc.id == doc_id
        assert updated_status == "indexed" and updated_count >= 1
        promote_generation(db, second_generation)
        db.commit()
        state = db.get(AppState, 1)
        current_chunks = db.scalars(select(Chunk).where(Chunk.generation_id == state.current_generation_id, Chunk.document_id == doc_id)).all()
        assert current_chunks and all(chunk.version_id != first_version_id for chunk in current_chunks)

        duplicate_generation = create_generation(db, "duplicate check")
        _, duplicate_count, duplicate_status = add_document(
            db,
            url="https://approved.example/another-copy",
            title="Duplicate content",
            text="Approved fixture content: sample fee is three tokens.",
            generation=duplicate_generation,
        )
        assert duplicate_status == "duplicate" and duplicate_count == 0
        duplicate_generation.status = "discarded"

        assert rollback_generation(db, first_generation.id)
        db.commit()
        state = db.get(AppState, 1)
        restored_chunks = db.scalars(select(Chunk).where(Chunk.generation_id == state.current_generation_id, Chunk.document_id == doc_id)).all()
        assert restored_chunks and all(chunk.version_id == first_version_id for chunk in restored_chunks)
        restored = db.get(Document, doc_id)
        assert restored.is_active is True
        assert initial_generation_id != first_generation.id
    finally:
        db.close()
