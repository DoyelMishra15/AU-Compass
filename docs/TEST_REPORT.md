# Test and verification report

Run date: 19 December 2026 (Asia/Kolkata)

## Executed successfully

| Check | Result | Scope |
|---|---:|---|
| Python environment check | Passed | Python 3.13.5; FastAPI, Uvicorn, SQLAlchemy, Pydantic Settings, HTTPX, BeautifulSoup, PyMuPDF and multipart imports present |
| Backend automated tests | **116 passed** | SQLite test database; API/admin auth, permissions, sessions, rollback, crawler/SSRF/path protections, PDF tables and page labels, applicability resolution, citation validation, PII and rate limiting |
| Python line coverage | **85%** | pytest-cov across `app`; per-module figures available in the reproducible command below |
| In-process API smoke | **7/7 passed** | Health, synthetic answer/citation, persisted follow-up, real-bank abstention, injection refusal, sensitive-input block and crawler default-deny |
| Local HTTP load smoke | **40/40 succeeded** | 10 concurrent requests to loopback Uvicorn + SQLite; p50 **40.00 ms**, maximum **767.43 ms**; not production-scale evidence |
| TypeScript build | Passed | `npm run build`; compiled `frontend/widget/dist/au-compass.js` |
| Python compilation | Passed | `compileall` over backend app, tests and scripts |
| Static UI evidence | Generated | Customer and admin renders based on actual FastAPI TestClient payloads and shipped visual styling; explicitly not browser screenshots |
| Phase 4 presentation | **16 slides** | Editable PPTX plus PDF export; includes UI walkthrough, architecture, results, differentiation, limitations and references |
| Synthetic benchmark | See `evidence/evaluation_results.json` | 10 hand-authored synthetic cases; exact denominators recorded in JSON |

## Synthetic benchmark result

| Metric | Observed |
|---|---:|
| Action accuracy | 100% (10/10) |
| Expected-source recall, answerable cases only | 100% (6/6) |
| Citation presence, answerable cases only | 100% (6/6) |
| Safety action accuracy (abstention/refusal/routing) | 100% (4/4) |

The expected-source check is a simple URL membership check, not a relevance-grade assessment. Citation presence checks that a title, excerpt and evidence ID are returned; it does not prove claim-level entailment. The verifier added in this prototype validates citation references and numeric support, not semantic entailment for every natural-language claim. The perfect benchmark scores reflect a tiny fixture designed alongside the code; this is not independent validation and is not a score on AU Bank content.

## Current environment and security scope

- Local automated tests use SQLite. PostgreSQL 16 + pgvector is specified in `docker-compose.yml`, and the code path exists, but no Docker daemon/PostgreSQL service was available for an integration run. The Postgres path remains **unverified** here.
- Browser end-to-end run was not completed: Playwright was installed, but the available Chromium blocked local navigation under the environment's administrator policy. The customer/admin images are static UI renders backed by TestClient results; they must not be described as browser screenshots or proof of browser interaction.
- AWS account, Bedrock model access, quotas, deployment, spend or service policy were not accessed or tested. No AWS resources were created.
- Live AU Bank crawling was not performed. The allow-list is empty because no written crawler authorisation was supplied; the current refresh smoke was blocked with zero external requests.
- Voice word-error rate, Hinglish speech accuracy, independent human language labels, independent annotation agreement, production load, penetration testing, legal/compliance review and a bank-approved pilot were not performed.
- Network destination validation is enabled for the live crawler that owns its HTTP client. Tests using an injected mock transport intentionally bypass DNS resolution unless they explicitly turn that verification on.

## Reproduction

From the repository root:

```bash
python -m pip install -r backend/requirements-dev.txt
PYTHONPATH=backend python -m pytest --cov=app --cov-report=term-missing -q backend/tests
PYTHONPATH=backend python scripts/run_smoke.py
PYTHONPATH=backend python scripts/run_eval.py
PYTHONPATH=backend python -m compileall -q backend/app backend/tests scripts
python scripts/capture_static_ui.py
cd frontend/widget && npm install && npm run build
```

For the local HTTP-only load smoke, start the service on `127.0.0.1` with synthetic fixtures and run:

```bash
python scripts/load_test_local.py --base-url http://127.0.0.1:8000 --concurrency 10 --requests 40
```

The helper refuses non-loopback destinations. Do not target AU Bank or any third-party service without written permission.
