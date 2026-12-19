# AU Compass local package quality scorecard

**Self-assessment: 91/100 for the local source + evidence + Phase 4 presentation package.** This is an engineering self-review, not an AUreka jury score, security certification or claim that the solution is production-ready.

| Dimension | Score | Why |
|---|---:|---|
| UC1 architecture and local feature coverage | 23/25 | Python/FastAPI core, embeddable widget, guarded ingestion, hybrid retrieval, applicability resolver, citations, follow-ups, admin controls and rollback are implemented locally. Multilingual quality and production integrations remain partial. |
| Correctness and evidence handling | 23/25 | Citation reference and numeric checks, source-status caveats, PDF page/table extraction, date parsing and safe abstention are tested. Full semantic entailment and bank-approved source precedence are not implemented. |
| Security and governance foundations | 23/25 | Default-deny allow-list, robots and redirect checks, encoded path protection, DNS/IP destination validation, sensitive-input blocks, PII masking, audit events and bounded per-process rate limiting are tested. No independent penetration test or bank IAM integration exists. |
| Testability, documentation and handoff | 22/25 | 116 passing tests, 85% app line coverage, API/load smoke evidence, reproducible scripts, limitations and editable 16-slide Phase 4 deck are included. PostgreSQL and browser E2E remain unverified; public GitHub and HackerEarth actions are not done. |
| **Total** | **91/100** | **A strong local prototype handoff, not a completed official submission or production release.** |

## What this score does not mean

- It does not mean the application has been deployed or integrated with AU Bank.
- It does not mean the benchmark represents real customer questions or bank policies.
- It does not mean the app has passed regulatory, accessibility, privacy or penetration testing.
- It does not mean the public GitHub repository has been published or the HackerEarth form has been submitted.

The remaining gaps are listed in `KNOWN_LIMITATIONS.md`, `PHASE4_SUBMISSION_CHECKLIST.md` and the presentation's readiness slide.
