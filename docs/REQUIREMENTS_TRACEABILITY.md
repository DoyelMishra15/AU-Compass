# UC1 requirement traceability — implementation status

Legend: **Implemented locally** means code and a related automated test exist in this prototype; **Partial** means only a constrained/demo path exists; **Not verified** means the code path is present but could not be exercised in the build environment; **Production dependency** means bank/organiser approval or integration is required.

| UC1 requirement / capability | Implementation | Status / qualification |
|---|---|---|
| Python FastAPI core and versioned REST API | `backend/app/main.py`, `/v1` routes | Implemented locally |
| Approved content only | Empty default-deny host/path allow-list; explicit upload permission gate | Implemented locally; written permission itself is external and not yet supplied |
| AU sitemap discovery | `services/crawler.py` | Implemented; does not run until allow-list scope exists |
| robots.txt and exclusions | Fail-closed robots retrieval and path exclusions | Implemented locally and tested with mock HTTP |
| Host/path allow-list and redirect safety | HTTPS-only content URLs; allow-list check on each URL/redirect; path segment boundary, credential-in-URL and non-standard port rejection | Implemented locally and tested |
| HTML/PDF ingestion | BeautifulSoup + PyMuPDF parser | Implemented locally; scanned PDFs without extractable text are rejected; OCR not included |
| Canonicalisation, dedupe and content versions | Canonical URL, SHA-256 content hash, exact duplicate check and version table | Implemented locally; near-duplicate clustering is not included |
| Incremental updates / old-source removal | Conditional ETag/Last-Modified, content hash changes, source retirement and index generations | Implemented locally; automatic document-discovery completeness is limited to the sitemap |
| 24-hour refresh | Process-local scheduled refresh every 24 hours | Implemented in single-process prototype; production needs managed scheduler/queue |
| Admin refresh, status, failure counts | Token-protected endpoints and admin page | Implemented locally |
| Rollback | Generation history and rollback endpoint | Implemented locally; tested with retirement/rollback case |
| Hybrid retrieval | BM25-style keyword ranking + 384d subword vector ranking + RRF; optional pgvector ordering | Implemented; Postgres/pgvector execution not verified in this environment |
| Multilingual query support | Language detection, query expansion and separate synthetic EN/HI/Hinglish fixtures | Partial; broader language parity and arbitrary translated answers unverified |
| Voice input | Browser Web Speech API with editable transcript | Partial; browser-dependent; WER/voice quality not measured |
| Grounded answers and citations | Extractive evidence passages, citation objects, numeric checks | Implemented locally for demo corpus; no real bank answers without approved material |
| Context across follow-ups | Persisted redacted session turns and query rewrite | Implemented locally and tested |
| Abstain / ambiguous variants | Evidence gate, variant clarification and conflict escalation | Implemented locally; confidence thresholds need bank-specific calibration |
| Conflict/stale/marked-discontinued handling | Same-variant/cohort/time conflict comparison and labelled marker caveat | Partial; authority rules/metadata precedence need bank approval |
| Secure-channel and support routing | No transaction/account operations; safe routing language and approved-source lookup | Partial; no bank-integrated support/secure-channel link |
| Prompt injection / sensitive data | Heuristic injection filters, sensitive-pattern block, PII redaction | Implemented as prototype controls; not a complete firewall/DLP system |
| Embeddable website widget | TypeScript Shadow DOM widget and script loader example | Implemented; browser visual test not verified here; bank embedding not authorised |
| Optional LLM abstraction | Extractive default + opt-in Bedrock Converse adapter for approved, non-synthetic sources | Implemented in code; Bedrock access and inference not tested |
| Production scalability, audit and operations | Stateless API-friendly layout, logs, rate controls, versioned generations | Partial; distributed queue, shared rate limits, WAF, RBAC/MFA, monitoring and DR remain |
| Evaluation | 10-case synthetic smoke benchmark | Partial; no independent human evaluation, real corpus or voice WER |
| AWS deployment | Documented cost/security path only | Not deployed; no account/credits/access assumed |
