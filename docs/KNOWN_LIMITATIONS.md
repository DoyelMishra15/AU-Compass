# Known limitations and production gaps

This is a functional local prototype, not a bank-approved or production-certified system.

1. **No AU Bank corpus is included.** Built-in content is fictional and watermarked. Live crawling is default-deny and has not been performed.
2. **No bank-side applicability precedence exists yet.** The resolver stores product variant, customer cohort, effective dates, status and facts when available, but authoritative precedence ranks and metadata validation must be agreed with the bank. A "discontinued for incremental sourcing" marker is retained and labelled; it does not establish existing-customer applicability.
3. **Offline generation is extractive.** It returns retrieved evidence rather than paraphrasing arbitrary approved passages into the user’s language. The optional Bedrock adapter is wired behind explicit configuration but was not invoked or tested. Cross-language answer generation for arbitrary bank content is not claimed.
4. **Language evaluation is narrow.** The synthetic examples include English, Hindi and Hinglish. Romanised Hindi spelling variation and full language parity require a larger independently labelled dataset. Voice WER has not been measured.
5. **Default embeddings are a fallback.** The 384-dimensional hashed subword vector is deterministic and multilingual in character coverage, but it is not a trained semantic sentence model. Sentence Transformers is optional and needs a model download and fresh evaluation.
6. **Confidence is heuristic.** It is not calibrated and should not be displayed as a probability or used as a bank decision threshold without calibration.
7. **Prompt-injection and sensitive-data detectors are heuristics.** They are not a complete firewall or DLP service. Security tests and threat modelling must be expanded.
8. **Admin authentication is a single shared bearer token.** Production requires bank SSO, RBAC/MFA, short-lived sessions, two-person approval for allow-list changes and managed secret storage.
9. **Rate limiting is in-memory and per process.** Distributed deployments need a shared limiter, WAF/abuse protection and operational monitoring.
10. **Scheduler is process-local.** For multiple production replicas, use a managed scheduler/queue with leader/duplicate-run protection, retries, observability and safe deployments.
11. **Crawler DNS validation is a pre-request defence, not a network perimeter.** The HTTP transport resolves the host separately; production must add egress firewall / VPC controls or a transport that pins validated destinations to close DNS-rebinding/TOCTOU risk.
12. **PostgreSQL/pgvector is not tested here.** Local automated tests use SQLite; Postgres extension, HNSW index and transaction behavior require a disposable integration-test database.
13. **No independent review.** Privacy, security, compliance, accessibility, WCAG, performance and banking policy must be reviewed by the bank and qualified reviewers before any customer-facing use.
