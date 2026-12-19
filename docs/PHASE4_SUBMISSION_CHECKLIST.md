# AUreka Phase 4 submission checklist

The supplied 19 December 2026 HackerEarth email states that **Source Code (public GitHub repository link)** and a **Solution Presentation (PowerPoint)** are mandatory; a live demo link is optional. Final submission is through HackerEarth.

## Package readiness

- [x] Reworked local source tree, requirements, configuration and automated tests packaged in ZIP.
- [x] README, setup, API, security, architecture, limitations and requirements traceability documentation.
- [x] Reproducible synthetic evaluation output, API smoke evidence and local-only HTTP smoke evidence.
- [x] Customer-facing and admin static UI renders generated from real FastAPI TestClient responses and labelled accurately (not browser screenshots).
- [x] New editable 16-slide Phase 4 solution presentation (`AU_COMPASS_PHASE4_SOLUTION.pptx`) and PDF viewing copy.
- [x] Original Idea Phase PPTX/PDF, earlier planning docs and supplied official AWS user guide preserved under `reference/`.
- [ ] Create or update a **public GitHub repository** under the participant's account and push this source tree. This workspace did not publish to GitHub.
- [ ] Complete the HackerEarth submission and verify the public repository URL and PPT upload before the stated deadline.

## Verified package evidence (19 Dec 2026)

- Backend tests: **116 passed**; application line coverage **85%** with SQLite.
- In-process API smoke: **7/7** passed.
- Local HTTP smoke: **40/40** successful requests at concurrency 10 on loopback Uvicorn/SQLite; p50 40.00 ms, max 767.43 ms. This is not production-scale evidence.
- TypeScript build and Python compileall passed.
- Synthetic benchmark: 10/10 action accuracy, expected-source recall 6/6 on answerable cases, citation-field presence 6/6 and safety-action accuracy 4/4. Very small, hand-authored fixtures; not AU Bank quality measurement.

## Claims to make accurately

- No AU Bank data has been crawled; no written crawler authorisation was supplied; the allow-list remains empty and refresh makes zero external requests.
- No AWS resources, Bedrock model, public hosting or live demo deployment were used.
- PostgreSQL/pgvector is implemented as a profile but remains unverified in this environment; SQLite was tested.
- Browser screenshots were not captured because Chromium blocked local navigation under environment policy. Static renders generated from API TestClient responses are included and labelled.
- Voice uses browser speech support in the current UI; speech word-error rate and Hinglish voice accuracy have not been measured.
- No independent security review, penetration test, privacy/compliance review or bank-approved pilot has occurred.
- GitHub publication and HackerEarth upload are still participant actions; this ZIP is not a public repository URL and has not been submitted to HackerEarth.
