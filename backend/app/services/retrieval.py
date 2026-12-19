import math
import re
from collections import Counter
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..models import AppState, Chunk, Document, DocumentVersion
from .embeddings import cosine_similarity, make_embedder
from .language import expand_query

TOKEN_RE = re.compile(r"[a-zA-Z]+|[\u0900-\u097F]+|\d+", re.U)

def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def bm25_scores(query_tokens: list[str], corpus_tokens: list[list[str]], k1: float = 1.5, b: float = 0.75) -> list[float]:
    n = len(corpus_tokens)
    if not n:
        return []
    doc_lens = [len(doc) for doc in corpus_tokens]
    avgdl = sum(doc_lens) / max(n, 1)
    doc_freq = Counter()
    for doc in corpus_tokens:
        doc_freq.update(set(doc))
    scores = []
    for doc, length in zip(corpus_tokens, doc_lens):
        tf = Counter(doc)
        score = 0.0
        for term in set(query_tokens):
            frequency = tf.get(term, 0)
            if not frequency:
                continue
            df = doc_freq.get(term, 0)
            idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
            denom = frequency + k1 * (1 - b + b * length / (avgdl or 1))
            score += idf * frequency * (k1 + 1) / denom
        scores.append(score)
    return scores


class HybridRetriever:
    def __init__(self, embedding_provider: str = "hashing", embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
        self.embedder = make_embedder(embedding_provider, embedding_model)

    def search(self, db: Session, query: str, top_k: int = 6) -> list[dict]:
        state = db.get(AppState, 1)
        if not state or not state.current_generation_id:
            return []
        rows = db.execute(
            select(Chunk, Document, DocumentVersion)
            .join(Document, Chunk.document_id == Document.id)
            .join(DocumentVersion, Chunk.version_id == DocumentVersion.id)
            .where(Chunk.generation_id == state.current_generation_id, Document.is_active.is_(True))
        ).all()
        if not rows:
            return []
        expanded = expand_query(query)
        q_tokens = tokenize(expanded)
        corpus = [tokenize(f"{version.title} {chunk.content} {version.metadata_json}") for chunk, doc, version in rows]
        lex_scores = bm25_scores(q_tokens, corpus)
        query_vector = self.embedder.encode([expanded])[0]
        vec_scores = [cosine_similarity(chunk.embedding, query_vector) for chunk, _, _ in rows]
        lex_order = sorted(range(len(rows)), key=lambda i: lex_scores[i], reverse=True)
        vec_order = sorted(range(len(rows)), key=lambda i: vec_scores[i], reverse=True)
        # PostgreSQL deployments use pgvector's native cosine-distance ordering when the extension/type is installed.
        try:
            if db.get_bind().dialect.name == "postgresql" and hasattr(Chunk.embedding, "cosine_distance"):
                native_ids = db.scalars(select(Chunk.id).where(
                    Chunk.generation_id == state.current_generation_id, Chunk.embedding.is_not(None)
                ).order_by(Chunk.embedding.cosine_distance(query_vector)).limit(len(rows))).all()
                row_index = {chunk.id: i for i, (chunk, _, _) in enumerate(rows)}
                native_order = [row_index[chunk_id] for chunk_id in native_ids if chunk_id in row_index]
                if native_order:
                    remaining = [i for i in vec_order if i not in set(native_order)]
                    vec_order = native_order + remaining
        except Exception:
            # Local SQLite / restricted database profiles use the in-process cosine fallback.
            pass
        lex_rank = {idx: rank+1 for rank, idx in enumerate(lex_order)}
        vec_rank = {idx: rank+1 for rank, idx in enumerate(vec_order)}
        results = []
        for idx, (chunk, doc, version) in enumerate(rows):
            rrf = 0.58 / (60 + lex_rank[idx]) + 0.42 / (60 + vec_rank[idx])
            if lex_scores[idx] <= 0 and vec_scores[idx] < 0.04:
                continue
            metadata = dict(version.metadata_json or {})
            results.append({
                "evidence_id": f"D{doc.id}-V{version.version}-C{chunk.chunk_index}",
                "document_id": doc.id,
                "version_id": version.id,
                "title": version.title,
                "url": doc.canonical_url,
                "excerpt": chunk.content[:1200],
                "source_type": version.source_type,
                "is_synthetic": bool(version.is_synthetic),
                "metadata": metadata,
                "score": float(rrf),
                "lexical_score": float(lex_scores[idx]),
                "vector_score": float(vec_scores[idx]),
            })
        results.sort(key=lambda r: r["score"], reverse=True)
        return results[:top_k]

    @staticmethod
    def normalised_confidence(results: list[dict]) -> float:
        if not results:
            return 0.0
        top = results[0]
        # Keep confidence conservative; this is a retrieval heuristic, not a calibrated probability.
        score = min(1.0, top["lexical_score"] / 8.0) * 0.65 + min(1.0, max(0.0, top["vector_score"])) * 0.35
        return round(score, 3)
