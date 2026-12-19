from pydantic import BaseModel, Field, HttpUrl
from typing import Any

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=3000)
    session_id: str | None = Field(default=None, max_length=64)
    language: str | None = Field(default=None, max_length=20)

class Citation(BaseModel):
    evidence_id: str
    title: str
    url: str
    excerpt: str
    source_type: str
    is_synthetic: bool = False
    status: str = "unknown"

class ChatResponse(BaseModel):
    session_id: str
    answer: str
    action: str
    language: str
    citations: list[Citation] = []
    confidence: float = 0.0
    warnings: list[str] = []
    synthetic_demo: bool = False

class UploadResponse(BaseModel):
    document_id: int
    title: str
    indexed_chunks: int
    generation_id: int

class RefreshResponse(BaseModel):
    run_id: int
    status: str
    discovered: int
    authorised: int
    fetched: int
    indexed: int
    held: int
    failures: int
    message: str
