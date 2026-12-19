# AU Compass — AI-Powered Conversational Banking Search Assistant

**AUREKA 2026 · UC1: AI Discovery Challenge**

AU Compass is a local-first, Python/FastAPI prototype for evidence-first conversational discovery over approved banking information. It is designed to retrieve passages, verify citations and numeric claims, ask for clarification, or abstain rather than invent a banking answer.

> **Important prototype boundary:** The included demo corpus contains fictional synthetic examples only. It is not AU Bank content and must not be presented as real product terms, fees, rates or policies. The crawler's allow-list is intentionally empty. No AU Bank page is fetched unless the organisers/bank first grant written permission for the exact host/path scope and that scope is configured by the operator. AU Compass is not an AU Bank service, integration or official decision channel.

## What is included

- FastAPI REST API, versioned under `/v1`, with Pydantic request/response validation.
- SQLite local mode; PostgreSQL 16 + pgvector Compose profile for a fuller development setup.
- HTML/PDF parsing, URL canonicalisation, content hashing, document versioning and duplicate detection.
- Sitemap discovery behind a default-deny host/path allow-list, robots.txt enforcement, exclusions, redirect re-checks and a scheduled guarded refresh every 24 hours while the app process is running.
- Hybrid retrieval: BM25-style lexical ranking plus deterministic 384-dimension multilingual subword vectors; optional Sentence Transformers adapter and native pgvector cosine ordering.
- Evidence-first extractive answers by default; verified source passages and numeric checks; abstention, variant clarification and conflict escalation.
- Persisted conversation sessions with PII masking; sensitive credential/account/card patterns are blocked before storage.
- English, Hindi and Hinglish query detection/normalisation. The synthetic demo includes separate language fixtures; general cross-language translation of arbitrary bank content is **not** claimed in offline mode.
- Responsive Shadow DOM JavaScript widget with text and browser speech-to-text input when supported; voice transcript is editable before submission.
- Bearer-token-protected admin status, refresh, source list, manual upload permission gate, source retirement, index-generation history and rollback.
- Optional Bedrock Converse adapter, only when explicitly enabled after model access, region, quota and use approval are confirmed. It is not called in the default local configuration.
- Automated tests, a small synthetic evaluation benchmark and a loopback-only load-test helper.

## Quick start — local SQLite

Requirements: Python 3.11 or later. The checked build was run with Python 3.13.5.

```bash
# From the AU_COMPASS_MVP directory
python3 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
cp .env.example .env
```

Edit `.env` and replace `ADMIN_API_TOKEN` with a strong random value. On macOS/Linux:

```bash
openssl rand -hex 32
```

The example file uses `sqlite:///./data/au_compass.db`, relative to the repository root. Keep `.env` private; it is ignored by Git. Do not add AWS credentials or real customer data to the repository.

Start the service from the repository root:

```bash
PYTHONPATH=backend python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open:

- Demo: <http://127.0.0.1:8000/demo>
- Admin: <http://127.0.0.1:8000/admin> (paste the local `ADMIN_API_TOKEN`)
- API docs: <http://127.0.0.1:8000/docs>
- Health: <http://127.0.0.1:8000/health>

The scheduled refresh starts after a short startup delay. With the supplied empty allow-list it records a blocked/no-authorisation run and makes **zero external website requests**.

## Build the widget

The compiled bundle is included at `frontend/widget/dist/au-compass.js` so the demo runs without a frontend build step. To rebuild it:

```bash
cd frontend/widget
npm install
npm run build
cd ../..
```

The project uses TypeScript with DOM APIs and no frontend framework. The widget isolates its styles and DOM inside a Shadow Root.

## Tests and evaluation

```bash
python -m pip install -r backend/requirements-dev.txt
PYTHONPATH=backend python -m pytest -q backend/tests
python scripts/run_smoke.py
python scripts/run_eval.py
```

The current backend suite has **116 passing tests** with **85% application line coverage**, and the in-process API smoke suite passes **7/7** checks. The expected-source, action and citation checks in `evidence/evaluation_results.json` are based on **10 hand-authored synthetic cases**. This is a smoke benchmark, not a statistically representative benchmark, not independent human evaluation and not a score on AU Bank content. It does not measure speech word-error rate or real-world customer task completion.

The current local HTTP smoke result is 40/40 successful requests at concurrency 10 against a local Uvicorn/SQLite instance (p50 40.00 ms, max 767.43 ms). This is not a production-scale performance claim. The load helper is restricted to loopback destinations by design:

```bash
python scripts/load_test_local.py --base-url http://127.0.0.1:8000 --concurrency 10 --requests 40
```

Do not target AU Bank, any third-party site or any service you do not own or have explicit permission to test.

## PostgreSQL + pgvector profile

The optional `docker-compose.yml` provides PostgreSQL 16 with the pgvector image and the API container. Docker was not available in the build environment, so this profile has **not** been run or verified here.

1. Copy `.env.example` to `.env`.
2. Set `ADMIN_API_TOKEN` and `POSTGRES_PASSWORD` to strong random values.
3. Run `docker compose up --build` from this directory.
4. Confirm the database extension and application health before use.

The app attempts to enable the `vector` extension and create a cosine HNSW index when the database role permits it. It falls back to lexical/in-process vector ranking if vector extension/index support is unavailable. For a real Postgres verification, run the test suite with a separate disposable Postgres database and `DATABASE_URL` pointing to it; do not point tests at production data.

## Approved-content ingestion and crawler setup

Do **not** populate `ALLOWED_HOSTS` or edit `config/allowlist.json` based solely on a sitemap or `robots.txt`. Both are discovery/technical policy inputs; neither is permission. Obtain written organiser/bank approval for the specific hosts and path prefixes first.

After approval, update `config/allowlist.json` with only the granted scope, e.g.:

```json
{
  "version": 1,
  "approved_scopes": [
    { "host": "approved.example", "path_prefixes": ["/approved-public-path/"] }
  ],
  "exclusions": ["/private/", "/login/", "/customer/"],
  "change_note": "Replace with the organiser's written authorisation reference"
}
```

This is an **illustrative example only**, not an authorisation and not an instruction to crawl AU Bank. Do not use it until the exact host and paths are formally approved. The admin upload flow also requires an explicit permission confirmation.

## Optional embeddings and LLM

- Offline default: `EMBEDDING_PROVIDER=hashing`. This is deterministic subword hashing, not a trained semantic embedding model.
- Optional multilingual embedding model: install `backend/requirements-embeddings.txt`, then set `EMBEDDING_PROVIDER=sentence-transformers` and the approved model name. Initial model download requires a separate network-enabled step; measure language quality rather than assuming it.
- Optional grounded generation: leave `LLM_PROVIDER=extractive` by default. Only set `LLM_PROVIDER=bedrock` and `BEDROCK_MODEL_ID` after confirming sandbox access, model availability, quota, region and organiser approval. Install `backend/requirements-aws.txt` when enabling it. AWS SSO credentials must be obtained through IAM Identity Center and MFA; do not create long-lived access keys.

## AWS sandbox guardrails

The supplied AUreka User Guide describes a USD 100 team-wide AWS budget, budget alerts at USD 15/30/50/80/90 and suspension at USD 100. The later submission note sets a more conservative intended target of about USD 40–50; this project creates no AWS resources and assumes no credits or account access. If access is provided, use the guide's IAM Identity Center + MFA + short-lived CLI SSO credentials, prefer Mumbai (`ap-south-1`) and on-demand/serverless resources, keep secrets in approved secret storage, use public/synthetic data only, check spend frequently and clean up resources. Avoid NAT Gateway, OpenSearch Serverless, EKS, SageMaker endpoints/notebooks and other always-on spend unless the organisers approve a costed exception.

See [AWS deployment path](docs/AWS_DEPLOYMENT_PATH.md).

## Phase 4 handoff

The editable [Phase 4 solution presentation](AU_COMPASS_PHASE4_SOLUTION.pptx) and [PDF viewing copy](AU_COMPASS_PHASE4_SOLUTION.pdf) are included. It covers the product, architecture, static UI/API walkthrough, measured local checks, differentiators, limitations and official references. The images are clearly labelled static renders, not browser screenshots. See [the presentation script](docs/PHASE4_PRESENTATION_SCRIPT.md), [quality scorecard](docs/QUALITY_SCORECARD.md), [submission checklist](docs/PHASE4_SUBMISSION_CHECKLIST.md) and [final submission steps](docs/FINAL_SUBMISSION_STEPS.md).

## Deployment status

This package is a locally tested prototype. It has **not** been deployed to AWS, hosted publicly, connected to AU Bank, authorised to crawl AU Bank or independently security-reviewed. The local Playwright browser verification was blocked by the build environment's browser policy; no browser screenshots are included or claimed. HTTP/API tests and TypeScript compilation were completed; see [the test report](docs/TEST_REPORT.md).

## Repository layout

```text
backend/                 FastAPI application, services, models and tests
frontend/demo/           Landing page and local admin console
frontend/widget/         TypeScript widget source and compiled bundle
config/                  Empty default-deny crawler allow-list
data/                    Local SQLite files are ignored by Git
scripts/                 Environment check, smoke/eval and local-only load test
docs/                    Architecture, API, security, setup and limitations
evidence/                Reproducible synthetic evaluation outputs
reference/               Supplied idea-phase documents and AUreka user guide
```

## Ownership and submission

Prepared for the AUreka UC1 submission as an individual-participant prototype. The source is ready to be placed in a public GitHub repository, but this working copy has not been pushed to GitHub. The Phase 4 email requires the public repository link and a solution presentation to be submitted through HackerEarth; the final submission itself must be completed by the participant. The original Idea Phase deck and source references are included under `reference/idea_phase/` as background, not as a replacement for a Phase 4 implementation presentation.
