# AU Compass MVP architecture

## Runtime path

1. The browser loads a small Shadow DOM widget from `/widget/au-compass.js`.
2. Text or an editable speech transcript is sent to the versioned FastAPI endpoint `/v1/chat`.
3. The API applies request-size/rate controls, prompt-injection checks and sensitive-data detection before persistence.
4. Language detection and query expansion normalise English, Hindi and Hinglish text. Simple follow-ups reuse the prior redacted turn.
5. Hybrid retrieval fuses BM25-style lexical ranking with a 384-dimensional subword vector ranking. A multilingual Sentence Transformers adapter is optional; the default hashing embedder is offline, deterministic and is not a semantic sentence model.
6. The source resolver checks applicability metadata and flags unresolved variants, marked-discontinued documents and conflicting fact values. It does not invent a precedence hierarchy; bank-approved precedence is an integration dependency.
7. The default answer path is extractive. It returns passages from retrieved evidence and verifies evidence IDs and numeric values before sending citations back to the widget. No LLM call is required for the local demo.
8. Insufficient evidence, unsupported operations, personal-advice requests, prompt-injection attempts and sensitive credentials are refused, clarified or routed to a secure official channel.

## Knowledge ingestion path

Sitemap discovery -> approved host/path gate -> robots.txt check -> redirect gate on each hop -> HTML/PDF parser (PDF page labels and detected table rows) -> clean/chunk -> content hash and exact duplicate check -> document version -> new index generation -> atomic generation promotion. If the refresh cannot complete safely, the prior generation remains active. A local scheduler runs a guarded refresh shortly after startup and every 24 hours while the process is running.

The allow-list in `config/allowlist.json` is intentionally empty. The code does not crawl the AU Bank website by default. A sitemap is only a candidate list; robots.txt is a crawler directive; written organiser/bank permission is the prerequisite for a fetch. A redirect target must also pass the approved scope. The live crawler also resolves destination DNS and blocks loopback, private, link-local and reserved IP addresses; DNS lookup failures fail closed.

## Storage profiles

- **SQLite local fallback:** zero additional service; vector similarity is computed in-process.
- **PostgreSQL + pgvector profile:** `docker-compose.yml` provides a local Postgres 16/pgvector container. With the `pgvector` package and extension installed, the embedding column is a `VECTOR(384)` and vector ordering uses pgvector cosine distance. The app creates an HNSW cosine index where the environment permits it.
- **Optional multilingual sentence model:** install `requirements-embeddings.txt`, set `EMBEDDING_PROVIDER=sentence-transformers`, and benchmark it against the offline hashing fallback before using it. Model download is a separate explicit setup step.

## What is and is not production-ready

Implemented for local prototype: API versioning, database-backed document/version/chunk storage, index generations and rollback, protected admin refresh/status/source routes, upload confirmation gate, language-aware retrieval, voice UI integration, security checks and a synthetic evaluation runner.

Not production-certified: bank-side RBAC/MFA, signed allow-list and maker-checker approvals, bank-approved precedence rules, calibrated confidence thresholds, full cross-language semantic quality, server-side approved STT, durable distributed queue, Redis rate limits, WAF, multi-AZ/DR, penetration testing and a bank-reviewed privacy/retention policy. These remain production pathway work.
