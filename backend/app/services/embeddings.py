import hashlib
import math
import re
from typing import Sequence

DIMENSIONS = 384

class HashingEmbedder:
    """Offline, deterministic multilingual subword vector fallback (not a sentence model)."""
    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        return [self._one(text) for text in texts]

    def _one(self, text: str) -> list[float]:
        vector = [0.0] * DIMENSIONS
        value = re.sub(r"\s+", " ", text.lower())
        features = []
        words = re.findall(r"[\w\u0900-\u097F]+", value)
        features.extend(words)
        for word in words:
            padded = f"^{word}$"
            for n in range(2, 5):
                features.extend(padded[i:i+n] for i in range(max(0, len(padded)-n+1)))
        for feature in features:
            digest = hashlib.sha256(feature.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % DIMENSIONS
            sign = 1.0 if digest[4] & 1 else -1.0
            vector[index] += sign
        norm = math.sqrt(sum(x*x for x in vector)) or 1.0
        return [x / norm for x in vector]

class SentenceTransformerEmbedder:
    def __init__(self, model_name: str):
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise RuntimeError("Install requirements-embeddings.txt to use Sentence Transformers") from exc
        self.model = SentenceTransformer(model_name)

    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        vectors = self.model.encode(list(texts), normalize_embeddings=True)
        return [[float(x) for x in row] for row in vectors]


def make_embedder(provider: str, model_name: str):
    if provider == "sentence-transformers":
        return SentenceTransformerEmbedder(model_name)
    return HashingEmbedder()


def cosine_similarity(a: Sequence[float] | None, b: Sequence[float] | None) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x*y for x, y in zip(a, b))
    na = math.sqrt(sum(x*x for x in a))
    nb = math.sqrt(sum(y*y for y in b))
    return dot / (na * nb) if na and nb else 0.0
