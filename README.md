# AU Compass

### AI-Powered Conversational Banking Search Assistant

**AUreka 2026 · UC1: AI Discovery Challenge**

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.5+-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![SQLite](https://img.shields.io/badge/SQLite-local-003B57?logo=sqlite&logoColor=white)](https://sqlite.org/)

AU Compass is a local-first, evidence-first banking information discovery prototype. It helps users find answers in approved documents, shows the supporting passage and citation, asks for clarification when variants are ambiguous, and abstains or refuses unsafe requests instead of inventing an answer.

> **Prototype boundary**
>
> - The included knowledge corpus is **fictional and synthetic**. It is not AU Bank content and must not be presented as real product terms, fees, rates, or policies.
> - No live AU Bank integration is included.
> - The crawler allow-list is empty, and no crawler authorisation or AU Bank documents have been supplied.
> - AWS deployment and Bedrock integration are not implemented or verified in this repository.
> - PostgreSQL 16 + pgvector is specified as an optional development profile, but that integration is not verified in the available environment.

---

## The problem

Bank customers often need to search across scattered policies, rates, fees, eligibility rules, and frequently asked questions. Traditional search returns documents rather than a clear, contextual answer, while unrestricted generative AI can combine uncertain sources or produce information that appears more authoritative than it is.

In banking, a useful answer must identify:

- the source from which the information came,
- the applicable product or customer variant,
- whether the claim is current and relevant,
- and when there is insufficient evidence to answer safely.

## The solution

AU Compass provides a conversational interface backed by an auditable retrieval and citation pipeline. It uses hybrid retrieval to find relevant passages, checks applicability and citation evidence, and returns an extractive answer from the indexed corpus.

When evidence is missing or ambiguous, AU Compass refuses sensitive data, abstains from unsupported answers, requests variant clarification, identifies conflicts, or redirects the user to an official or secure channel.

## Target users

- **Bank customers** who need help discovering public banking information.
- **Customer-support teams** who need a referenceable, evidence-led research assistant.
- **Compliance and content teams** who need source visibility, document versions, index generations, and rollback.
- **Product and engineering teams** evaluating a safe conversational discovery pattern before a bank-approved pilot.

AU Compass is a discovery prototype. It does not provide personalised financial advice, execute transactions, access account data, or replace an official banking channel.

---

## Key innovations

- **Evidence-first answers** — responses are based on retrieved passages and require validated citation references and numeric support.
- **Safe abstention** — unsupported, out-of-scope, conflicting, or sensitive requests are handled rather than answered speculatively.
- **Variant-aware resolution** — product variants, cohorts, effective dates, status, and stored fact values are considered when resolving applicability.
- **Hybrid retrieval** — BM25-style lexical ranking is combined with deterministic 384-dimensional subword vectors.
- **Default-deny crawling** — host, path, robots, redirect, DNS, private-network, and reserved-address checks protect against accidental or unauthorised retrieval.
- **Generation-based indexing** — content hashes, document versions, duplicate detection, atomic promotion, source retirement, and rollback preserve a recoverable knowledge state.
- **Privacy-conscious conversations** — PII patterns are masked before ordinary conversation storage, while credentials, account numbers, and card-like values are blocked.
- **Multilingual interaction** — English, Hindi, and Hinglish detection and fixtures are implemented, with browser voice transcripts that remain editable before submission.
- **Optional adapters** — Sentence Transformers embeddings and Amazon Bedrock extraction are available behind explicit configuration; neither is needed for the default local demo.

---

## How it works

```text
User query
    |
    v
Widget or REST client
    |
    v
Security checks + language normalisation
    |
    v
Hybrid retrieval: lexical + vector ranking
    |
    v
Applicability and conflict resolution
    |
    v
Citation and numeric verification
    |
    v
Extractive answer, clarification, or safe abstention
    |
    v
Cited response returned to the interface
```

### Knowledge ingestion

```text
Authorised source
    -> host/path allow-list
    -> robots.txt
    -> redirect and DNS validation
    -> HTML/PDF parsing
    -> cleaning and chunking
    -> content hashing and duplicate detection
    -> document version
    -> new index generation
    -> atomic promotion
```

The crawler is disabled by default from external action: the shipped allow-list is empty and a scheduled refresh with no authorised scope returns a blocked/no-authorisation result. Live crawling requires separately approved hosts and paths, configured by the operator.

The current knowledge state is stored as active documents, versions, chunks, index generations, audit records, and crawl runs. A failed refresh leaves the previously promoted generation active.

---

## Interface preview

The repository includes static UI renders as submission evidence. They are not browser screenshots or claims of Playwright verification.

| Demo interface | Admin console |
|---|---|
| [![AU Compass demo render](evidence/screenshots/demo_static_render.png)](evidence/screenshots/demo_static_render.png) | [![AU Compass admin render](evidence/screenshots/admin_static_render.png)](evidence/screenshots/admin_static_render.png) |

The demo is available at `http://127.0.0.1:8000/demo`, and the protected admin console is at `http://127.0.0.1:8000/admin` after local setup.

---

## Technology stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11+, FastAPI, Pydantic, SQLAlchemy |
| Local data | SQLite |
| Optional data profile | PostgreSQL 16, pgvector |
| Retrieval | BM25-style lexical scoring and 384-dimensional subword hashing; optional Sentence Transformers |
| Parsing | Beautiful Soup for HTML, PyMuPDF for PDF |
| Frontend | TypeScript, DOM APIs, Shadow DOM; no UI framework |
| API | Versioned REST endpoints and generated OpenAPI documentation |
| Testing | pytest, pytest-cov, FastAPI TestClient |
| Optional deployment profile | Docker Compose |
| Optional grounded generation | Amazon Bedrock Converse adapter, disabled by default |

---

## API overview

Base path: `/v1`. Interactive documentation is served at `/docs`.

### Public endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Process and scheduler status |
| `GET` | `/v1/config` | Supported languages and interface boundaries |
| `POST` | `/v1/chat` | Submit a conversational query |
| `GET` | `/v1/sources` | List sources in the active index |

Example chat request:

```json
{
  "message": "What is the monthly charge for Demo Savings Account Alpha?",
  "session_id": null,
  "language": "en"
}
```

The response contains `session_id`, `answer`, `action`, `language`, `citations`, `confidence`, `warnings`, and `synthetic_demo`. Confidence is a retrieval heuristic, not a calibrated probability.

### Protected admin endpoints

All admin routes require `Authorization: Bearer <ADMIN_API_TOKEN>`.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/v1/admin/status` | Generation, document, chunk, allow-list, and crawl status |
| `POST` | `/v1/admin/refresh` | Trigger the guarded crawler refresh |
| `GET` | `/v1/admin/sources` | List indexed documents and versions |
| `POST` | `/v1/admin/sources/{document_id}/retire` | Retire a source from the active generation |
| `GET` | `/v1/admin/generations` | List index generations |
| `POST` | `/v1/admin/rollback/{generation_id}` | Reactivate a previous generation |
| `POST` | `/v1/admin/ingest` | Upload and index an explicitly authorised source |

See [the API reference](docs/API.md) for request and response details.

---

## Fresh-clone setup

### Prerequisites

- Python 3.11 or later
- Node.js and npm
- A browser
- Optional: Docker for the PostgreSQL/pgvector profile

Clone and enter the repository:

```bash
git clone https://github.com/DoyelMishra15/AU-Compass.git
cd AU-Compass
```

### 1. Create the Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
```

On Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
```

Create a private `.env` in the repository root. This project does not include a checked-in environment template.

```bash
cat > .env <<'EOF'
DATABASE_URL=sqlite:///./data/au_compass.db
ADMIN_API_TOKEN=replace-with-a-long-random-local-token
CRAWL_SCHEDULER_ENABLED=true
ALLOWED_HOSTS=
DEMO_SEED_ENABLED=true
EMBEDDING_PROVIDER=hashing
LLM_PROVIDER=extractive
CORS_ORIGINS=http://127.0.0.1:8000,http://localhost:8000
EOF
```

Generate a token with `openssl rand -hex 32` where available, or substitute a strong independently generated value. Never commit `.env`.

### 2. Build the widget

The repository includes a compiled widget, so this step is optional for normal demo use.

```bash
cd frontend/widget
npm install
npm run build
cd ../..
```

### 3. Launch the backend

From the repository root:

```bash
PYTHONPATH=backend python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open:

- Demo: http://127.0.0.1:8000/demo
- Admin: http://127.0.0.1:8000/admin
- Swagger/OpenAPI: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

On Windows, set `PYTHONPATH=backend` in the shell environment before starting Uvicorn.

---

## Testing and verification

Install the development dependencies and run the backend suite:

```bash
python -m pip install -r backend/requirements-dev.txt
PYTHONPATH=backend python -m pytest -q backend/tests
```

Run with coverage:

```bash
PYTHONPATH=backend python -m pytest --cov=app --cov-report=term-missing -q backend/tests
```

Run the local-only API smoke and synthetic benchmark:

```bash
PYTHONPATH=backend python scripts/run_smoke.py
PYTHONPATH=backend python scripts/run_eval.py
```

Compile Python sources and build the widget:

```bash
PYTHONPATH=backend python -m compileall -q backend/app backend/tests scripts
cd frontend/widget && npm run build
```

### Current local results

The following results were verified in this repository environment:

| Check | Result |
|---|---:|
| Backend automated tests | **119 passed** |
| Application line coverage | **84%** |
| In-process API smoke | **7/7 passed** |
| Synthetic evaluation | **10/10 action cases passed** |
| TypeScript widget build | **Passed** |
| PostgreSQL/pgvector integration | **Not verified** |
| Live browser end-to-end test | **Not verified** |

The synthetic benchmark contains 10 hand-authored cases. On that fixture set, action accuracy was 100%, expected-source recall was 100% for the six answerable cases, citation presence was 100%, and safety-action accuracy was 100% for the four safety/routing cases. These numbers are smoke evidence only: the fixture is not independent human evaluation and does not represent AU Bank content or real customer task completion.

Coverage and test counts can change as the codebase evolves. Use the commands above to verify the current checkout.

---

## Optional PostgreSQL + pgvector profile

The repository includes a Docker Compose profile for PostgreSQL 16 and pgvector:

```bash
cat > .env <<'EOF'
POSTGRES_PASSWORD=replace-with-a-long-random-postgres-password
ADMIN_API_TOKEN=replace-with-a-long-random-admin-token
EOF

docker compose up --build
```

The profile exposes PostgreSQL only on loopback port `5433` and the application on `127.0.0.1:8000`.

Docker and PostgreSQL/pgvector integration were not available for verification in the environment used for this submission. The profile remains an unverified optional development path and requires a disposable database for integration testing.

---

## Optional crawler and model configuration

The shipped `config/allowlist.json` is empty and must not be populated from a sitemap or robots.txt alone. Written organiser/bank permission is required for the exact hosts and path scopes. The crawler also enforces robots.txt, redirect scope, DNS safety, and private/reserved address blocking.

Manual ingestion additionally requires an explicit `source_authorised=true` confirmation. That confirmation records an operator assertion; it is not proof that permission exists.

Optional embeddings:

```bash
python -m pip install -r backend/requirements-embeddings.txt
```

Set `EMBEDDING_PROVIDER=sentence-transformers` and the approved model name explicitly. Optional Bedrock support requires `backend/requirements-aws.txt`, Bedrock model access, region/quota approval, and an explicitly configured model. It is extractive by default and must not be enabled without the required organisational approvals.

---

## Project structure

```text
backend/
  app/
    api/admin.py          Protected admin routes
    services/             Crawler, retrieval, resolver, embeddings, LLM, security
    main.py               FastAPI application and public routes
    db.py, models.py      SQLAlchemy storage
    schemas.py, config.py  API validation and configuration
  tests/                 Backend automated test suite
frontend/
  demo/                  Demo page and admin console
  widget/
    src/widget.ts        TypeScript Shadow DOM widget
    dist/                Compiled widget bundle
config/
  allowlist.json         Empty default-deny crawler configuration
scripts/
  run_smoke.py           In-process API smoke
  run_eval.py            Synthetic benchmark
  load_test_local.py     Loopback-only HTTP load helper
  check_env.py           Dependency/environment check
docs/
  API.md                 API reference
  ARCHITECTURE.md        Runtime and ingestion architecture
  SECURITY.md            Security design and boundaries
  KNOWN_LIMITATIONS.md   Production gaps
  TEST_REPORT.md         Verification record
evidence/
  evaluation_results.json
  api_smoke_results.json
  screenshots/           Static UI renders
reference/
  idea_phase/            Original idea-phase artefacts
  official/              Submission requirement excerpt
```

---

## Known limitations

- No AU Bank data, crawler authorisation, or live bank integration.
- No bank-approved applicability precedence or policy review.
- Offline answers are extractive rather than free-form generated responses.
- The multilingual and voice capabilities are not independently evaluated.
- Shared bearer-token admin authentication is suitable only for local use.
- Rate limiting is in-memory and process-local.
- PostgreSQL/pgvector, AWS, Bedrock, distributed scheduling, penetration testing, independent accessibility review, and bank compliance review remain unverified.

Read [the architecture](docs/ARCHITECTURE.md), [known limitations](docs/KNOWN_LIMITATIONS.md), and [security notes](docs/SECURITY.md) for the full scope.

## Submission artefacts

- [Idea-phase source deck PDF](reference/idea_phase/DOYEL_MISHRA_AU_COMPASS_IDEA.pdf)
- [Idea-phase source presentation](reference/idea_phase/DOYEL_MISHRA_AU_COMPASS_IDEA.pptx)
- [Phase 4 presentation script](docs/PHASE4_PRESENTATION_SCRIPT.md)
- [Submission checklist](docs/PHASE4_SUBMISSION_CHECKLIST.md)
- [Final submission steps](docs/FINAL_SUBMISSION_STEPS.md)
- [Test report](docs/TEST_REPORT.md)
- [AWS deployment path](docs/AWS_DEPLOYMENT_PATH.md)

## Disclaimer

AU Compass is an individual-participant prototype for AUreka 2026 evaluation. It is not an AU Bank product, official information service, or banking decision system. Do not use the synthetic demo data as real banking guidance.
