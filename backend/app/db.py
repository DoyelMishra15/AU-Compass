from contextlib import contextmanager
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from .config import get_settings
from .models import Base

settings = get_settings()
url = settings.database_url
connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
kwargs = {"future": True, "pool_pre_ping": True, "connect_args": connect_args}
if url in ("sqlite://", "sqlite:///:memory:"):
    kwargs["poolclass"] = StaticPool
engine = create_engine(url, **kwargs)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False, future=True)

def init_db() -> None:
    if engine.dialect.name == "postgresql":
        try:
            with engine.begin() as conn:
                conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        except Exception:
            # The application can still run in lexical fallback mode if extension creation is not permitted.
            pass
    Base.metadata.create_all(bind=engine)
    if engine.dialect.name == "postgresql":
        try:
            from pgvector.sqlalchemy import Vector  # noqa: F401
            with engine.begin() as conn:
                conn.execute(text("CREATE INDEX IF NOT EXISTS ix_chunks_embedding_hnsw ON chunks USING hnsw (embedding vector_cosine_ops)"))
        except Exception:
            # HNSW is an optimisation. The prototype can operate without it on a small corpus.
            pass

@contextmanager
def session_scope():
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
