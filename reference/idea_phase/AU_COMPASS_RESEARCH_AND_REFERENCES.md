# AU Compass: research, technical decisions and source register

All web sources accessed **4 Dec 2026**. Tier: **P** = primary (bank, regulator, cloud vendor docs), **V** = vendor marketing/claims, **S** = secondary (press, consultancy). Vendor claims are marked as claims, not facts about performance.

## 1. Source register

| ID | Source | URL | Supports | Tier | Caveat |
|---|---|---|---|---|---|
| S1 | AUreka UC1 problem statement (provided PDF) | UC1_AI_Discovery_Conversational_Search_Assistant3b2aaca.pdf | All requirements | P | Authoritative; UC2–UC4 not used |
| S2 | AU Bank robots.txt | https://www.au.bank.in/robots.txt | Lists sitemap-index.xml, sitemap.xml, blog-sitemap.xml; generic crawlers allowed; some scrapers disallowed | P | robots.txt is a technical directive, **not authorisation**. Authorised crawl scope must come from the bank/organisers |
| S3 | NSE filing: change of website domain (28 Oct 2025) | https://nsearchives.nseindia.com/corporate/SUMIT1_28102025191737_Change_of_website_domain.pdf | Domain migrated from aubank.in to au.bank.in | P | |
| S4 | AU Bank fee documents (observed on public pages) | Schedule of Charges: https://www.au.bank.in/schedule-charges ; service-fee page: https://www.au.bank.in/service-fee ; PDF with "discontinued for incremental sourcing" marker: https://www.au.bank.in/content-fragmnets/pdf/service-fees/fincare/savings-account/Pro-Priority%20Savings%20Account.pdf ; legacy PDF effective 1 Jul 2017 (current-account family, /old/ path): https://www.au.bank.in/content-fragmnets/pdf/service-fees/current-account/old/SHUBH-SHURUAAT-AU-SAMRIDDHI_old.PDF | Fee info in PDFs; Schedule of Charges "effective 5 Apr 2026"; legacy PDFs under /old/; one PDF marked "discontinued for incremental sourcing"; some PDFs say "refer www.aubank.in" | P | Not exhaustively crawled. **The marker alone does not establish whether terms still apply to existing customers; the bank must confirm.** I make no assumption either way |
| S5 | AU Bank blog: savings account fees (Nov 2022) | https://www.au.bank.in/blogs/savings-account-fees-what-they-are-and-how-much-they-cost | Dated blog content also discusses fees | P | Figures not compared with S4 here: product variants differ, so no conflict is asserted |
| S6 | AU Bank "auro" chatbot page | https://www.au.bank.in/personal-banking/auro | Bank runs an AI-based chatbot; answers automated | P | No technical detail published, so capabilities not assessed |
| S7 | AU Bank blog: WhatsApp Banking | https://www.au.bank.in/blogs/whatsapp-banking-use-features-and-benefits | Existing WhatsApp channel | P | Dated Aug 2022 |
| S8 | AWS Transcribe: supported languages | https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.html | Hindi (hi-IN) and Indian English (en-IN) in batch and streaming | P | Quality on Hinglish not documented |
| S9 | AWS Transcribe: streaming language identification | https://docs.aws.amazon.com/transcribe/latest/dg/lang-id-stream.md | Multi-language identification example for a stream alternating en-US and hi-IN; PCM only for multi-language ID | P | Latin-script Hinglish output not documented |
| S10 | Sarvam docs: Saaras v4 (current documented model) and Saarika deprecation notice | https://docs.sarvam.ai/api/getting-started/models/saaras ; https://docs.sarvam.ai/api/getting-started/models/saarika.md | Saaras v4 documented as the current model: 22 Indian languages plus English, output modes including transcribe, translate, verbatim, transliteration and code-mixed; REST up to 30 s, batch for longer audio. Saarika v2.5 is marked deprecated | V | **Vendor documentation and vendor claims; not my measured results.** Model/version wording differs between some docs pages, so confirm the model name and limits at integration time. External service: needs organiser/bank approval for audio leaving AWS |
| S11 | AWS Bedrock Knowledge Bases web crawler | https://docs.aws.amazon.com/bedrock/latest/userguide/kb-managed-ds-webcrawler.html | Managed crawler accepts sitemaps, respects robots.txt, no document-level ACLs | P | I build my own for dedupe/versions/conflicts |
| S12 | AWS: Titan Text Embeddings V2 announcement | https://aws.amazon.com/about-aws/whats-new/2024/06/amazon-titan-text-embeddings-v2-bedrock-knowledge-bases | 100+ languages in pre-training; 1024/512/256 dimensions | P | Pre-training coverage is not retrieval quality on Hinglish |
| S13 | AWS Bedrock Guardrails: components | https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-components.html | Prompt-attack, sensitive-information and contextual-grounding filters; prompt-attack filter described as probabilistic ML; ApplyGuardrail works with any model | P | Availability in the competition sandbox unknown |
| S14 | RBI FREE-AI Committee Report (13 Aug 2025) | https://rbi.org.in/scripts/PublicationReportDetails.aspx?ID=1306 | Seven sutras, 26 recommendations on responsible AI in finance | P | A committee report; I say "informed by", not "compliant with" |
| S15 | Business Standard: AU SFB and Intellect Purple Fabric (May 2026) | https://www.business-standard.com/markets/capital-market-news/au-small-finance-bank-collaborates-with-intellect-to-accelerate-its-ai-first-banking-transition-126051900541_1.html | Bank's stated AI-first direction | S | Context only |
| S16 | IBS Intelligence: AI-native loan origination with AWS | https://ibsintelligence.com/?p=573788 | Bank already works with AWS; multilingual AI engagement mentioned | S | Context only |
| S17 | au.bank.in/llms.txt | https://www.au.bank.in/llms.txt | The bank publishes an AI-readable site index | P | Existence suggests openness to AI use; not an authorisation |

## 2. Key findings and how they changed the design

1. **The site shows why applicability matters as much as freshness.** Domain migration (S3), legacy fee PDFs under /old/ paths and a "discontinued for incremental sourcing" marker (S4), and several page types covering fees (S4, S5) justify canonicalisation, redirect handling and an applicability-aware source model (section 6). A legacy or marked-discontinued document is not automatically invalid for existing customers, nor automatically valid: that needs bank confirmation. Observations only; not a claim about internal systems.
2. **AU Bank already has chatbot, WhatsApp and video banking channels** (S6, S7). AU Compass is positioned as a website-content-grounded, cited, continuously refreshed discovery layer, not as a replacement for transactional channels. No claim is made that the bank lacks any capability.
3. **Fee data lives in PDF tables** (S4). Table-aware PDF parsing and numeric verification are therefore core, not optional.
4. **Three sitemaps are listed** (S2), and the bank publishes an llms.txt (S17). Sitemaps give candidate URLs and robots.txt gives crawler directives; neither is permission. Crawling needs an explicit approved allow-list (section 7). llms.txt may help discovery but is not an authorisation.
5. **Speech:** AWS documents hi-IN and en-IN, plus multi-language ID for alternating streams (S8, S9). Latin-script Hinglish is not documented, so voice quality is a measured outcome. Sarvam documents Saaras v4 as its current model with code-mixed output modes (S10); Saarika v2.5 is deprecated and excluded. All of this is vendor documentation, not my result, and Sarvam is an external service needing approval.
6. **Guardrail filters are probabilistic** (S13), so the design adds deterministic detectors and reports attack success rate.
7. **Managed crawling exists** (S11). Build vs buy: I build for control of dedupe, versioning and conflict logic; managed crawler remains a fallback.

## 3. Technology decisions (needed? fit? alternative? trade-off? prototype or production?)

| Technology | Why needed | Fit to UC1 | Alternative | Trade-off | Scope |
|---|---|---|---|---|---|
| Python 3.11 + FastAPI + Pydantic | Core backend, async I/O for LLM/STT calls, typed validation, auto OpenAPI docs | Secure documented, versioned APIs (T5.3) | Flask, Django, Node | FastAPI is lighter than Django; fewer batteries (admin UI is custom) | P |
| PostgreSQL + pgvector | One store for chunks, vectors, metadata, versions | Metadata filters + vectors + transactions in one place | OpenSearch, Pinecone, Qdrant | Fewer moving parts; scaling vectors beyond millions needs tuning or OpenSearch | P (RDS/Aurora in PP) |
| BM25 keyword search (Python library, custom tokenizer) | Exact terms (fee names, product names) that embeddings blur | Hybrid retrieval (T2.1) | Postgres full-text, OpenSearch | Postgres FTS is not true BM25 and tokenises Devanagari poorly; in-process BM25 is simple but needs rebuild per generation | P; OpenSearch in PP |
| Embeddings: Titan V2 (Bedrock) or open multilingual model (Sentence Transformers) | Semantic matching across English/Hindi | Multilingual retrieval (T3.1) | Cohere multilingual (Bedrock) | Titan = managed, no GPU; open model = control and offline, but needs compute. Choose by Recall@k on my Hinglish set | P |
| Cross-encoder reranker | Sharper top-k | Relevance | None (skip) | Extra latency; keep only if ablation shows gain | P (optional) |
| LLM via own interface (Bedrock model / ChatGPT API) | Answer composition | Provider independence required by brief resources | Direct SDK calls | Slight abstraction overhead | P |
| Authorisation gate + signed allow-list (own code) | Sitemap and robots.txt are not permission | T1.0, T1.5 | Rely on crawler defaults or Bedrock's managed crawler scope | Small extra code and an approval workflow; gives provable, auditable scope | P |
| Applicability-aware resolver (own code, metadata schema) | Legacy/marked-discontinued documents must not be wrongly dropped or wrongly assumed valid, and variant differences are not conflicts | T1.8, T1.11 | Rank by recency only | Needs metadata extraction with confidence and bank-approved precedence; wrong metadata is possible, so "unknown" status and admin overrides exist | P |
| Citation verifier (claim ↔ evidence, numeric match) | Make citations verifiable, not decorative | T2.2, T4 | Trust model-written citations | Extra latency and cost; cheap numeric checks first, LLM judge only for disputed claims | P |
| STT adapter (Transcribe, Sarvam Saaras v4, OpenAI) | Voice input is must-have | T3.2 | Browser Web Speech API | Replaceable adapter; choose by my own measured WER; Web Speech API quality/data handling not controllable; external vendors need approval | P |
| Bedrock Guardrails (optional layer) | Prompt-attack and PII filters | T4.1 | Own classifier/rules | Managed and quick; probabilistic; sandbox availability unknown | P if available |
| TypeScript widget, Shadow DOM | Embed without CSS clashes, small bundle | T5.1–T5.2 | iframe, React app | Shadow DOM isolates styles; iframe isolates more but is harder to style/resize | P |
| ECS Fargate + ALB + autoscaling | Concurrency without managing servers | T6.1 | Lambda, EKS | Fargate is simple for containers; Lambda cold starts hurt streaming; EKS is overkill | P (basic) |
| SQS + EventBridge Scheduler | Decouple crawl, 24 h schedule | T1.7 | Celery/Redis, cron | Managed and durable; Celery is fine locally | P |
| Redis (ElastiCache) | Cache and session store | Latency, cost | DynamoDB with TTL | Redis simpler for caching; DynamoDB cheaper at rest | P/PP |
| CloudWatch + OpenTelemetry | Logs, metrics, alarms | T6.2 | Grafana stack | Native in AWS sandbox | P (basic) |

## 4. Differentiator evaluation (A–K)

| Candidate | Verdict | Reason |
|---|---|---|
| A Evidence-first generation | **Core** | Required by brief; makes everything else testable |
| B Hybrid retrieval + rerank | **Core (enabler)** | Needed for fee/product terms plus Hindi semantics; not a differentiator alone |
| C Multi-page decomposition | **Core** | Brief requires multi-page questions |
| D Citation verification (claim and number level) | **Headline differentiator** | Turns "citations" from decoration into a checked property |
| E Source authority and freshness | **Headline differentiator** | Directly evidenced by the site's legacy PDFs and migration |
| F Contradiction detection | **Included, scoped** | Rule-based on extracted facts (fees, dates); full semantic detection is a stretch goal |
| G Automated refresh operations | **Headline differentiator** | Mandatory Task 1 and the usual weak spot of RAG demos |
| H Multilingual understanding | **Core** | Mandatory Task 3 |
| I Voice discovery | **Core** | Mandatory Task 3 |
| J Abstention and routing | **Core** | Mandatory Task 2 |
| K Privacy-preserving analytics and content-gap insight | **Light, business-value link** | Aggregated redacted abstention topics; no extra build beyond logging |

Chosen identity: **a continuously refreshed, multilingual, evidence-grounded banking knowledge interface.**

## 5. Comparison with alternatives (typical approaches, not verified products)

No commercial product, AU Bank's chatbot, or competitor was tested. "Typical" columns describe common design patterns; wording is deliberately hedged ("varies", "depends on setup").

| Capability | Typical keyword site search | Typical FAQ / rule-based bot | Typical ungrounded LLM chat | AU Compass (design intent, not built) |
|---|---|---|---|---|
| Answers limited to approved pages | Returns pages, not composed answers | Yes for authored topics; limited coverage | Depends on grounding setup | Designed in |
| Claim-level citations | Page links only | Varies | Depends on setup; checking varies | Designed in, with number verification |
| Applicability, date, precedence rules | Ranking signals vary | Usually manual upkeep | Not inherent to the approach | Designed in |
| Combines facts from several pages | Not by design | Limited to authored answers | Possible; grounding varies | Designed in |
| Hindi, Hinglish, voice | Varies by product | Varies by product | Varies by product | Planned; measured per language |
| Abstains and routes to official channel | Not applicable | Fallback intents are common | Depends on setup | Designed in; tested on out-of-scope set |

**AU Bank's existing chatbot (auro):** its public page (S6) describes it as AI-based with automated answers. Its retrieval method, grounding, citations, language and voice capabilities, and freshness handling are not publicly documented, so they are **not assessed**. WhatsApp Banking (S7) and video banking are existing channels, also not compared.

## 5a. Personal-detail claims check (deck slide 14 and cover)

| Claim | Source in this conversation or your supplied information | Status in deck |
|---|---|---|
| Name: Doyel Mishra | Supplied by you (file naming, request) | Kept |
| B.Tech CSE, C.V. Raman Global University, Bhubaneswar | Your saved profile | Kept; please confirm |
| Class of 2027 | Your saved profile ("Graduating June 2027") | Shown as "Class of 2027" (no month claimed); please confirm |
| Individual participant | **Confirmed by you** in this session | Deck, notes and documents now state you participate as an individual and all responsibilities are yours; no team wording remains |
| CareerLens AI "deployed on Render" | Your saved project notes mention a deployed FastAPI app, but it was not stated in this conversation | Reduced to "CareerLens AI, a resume-analysis app", flagged as context not AU Compass progress; confirm before keeping |
| "Multilingual RAG prototype in development" | Your saved notes describe a multilingual knowledge platform at an early stage with retrieval not yet built | **Removed** the RAG wording; the deck names no other prior project |

## 6. Not verified (do before or during the prototype)

- **Crawl authorisation:** the exact scope organisers/bank authorise for the competition. No permission is assumed or claimed.
- **Whether a document marked "discontinued for incremental sourcing" still applies to existing customers** (the marker alone does not establish it), and the bank's actual precedence order between document types. My precedence table is a proposal.

- Which Bedrock models, Guardrails, Transcribe and OpenAI endpoints are enabled in the sandbox, and their limits and pricing.
- Total sitemap URL count and whether key pages are client-rendered (would need headless browser fetching).
- Whether the site has Hindi pages (affects bilingual retrieval design).
- Quality of any speech engine on Latin-script Hinglish.
- DPDP Act and RBI technology/outsourcing requirements for a production deployment (only RBI FREE-AI was reviewed; secondary sources mention DPDP, not verified here).
- Whether fee-page figures across page types actually conflict for the same product (observed only that multiple page types discuss fees).

## 7. Crawl authorisation model (design; no permission assumed)

| Concept | What it is | How AU Compass treats it |
|---|---|---|
| Sitemap | A list of URLs the site publishes (S2 lists three) | Candidate URLs only. Inclusion never grants permission |
| robots.txt | The site's technical crawler directives | Obeyed as a necessary condition; allowing a path there is not authorisation |
| Authorisation | Explicit approval by the bank/organisers of what may be crawled | The only thing that permits a fetch |

**Workflow:** (1) discover candidates from sitemaps; (2) every candidate passes a gate: host and path match the approved allow-list, no exclusion matches, robots.txt allows, rate budget available; (3) pass → fetch; fail → "held for review" with the reason; (4) redirects are followed only if the target is also allow-listed; (5) the allow-list is a signed, versioned config in the repository/config store; any change is audit-logged and can be rolled back; production adds a second, bank-side approver (maker-checker), while in the prototype the author is the only administrator; (6) the admin console shows discovered vs authorised vs held counts; (7) default deny: a new section of the site is never crawled until approved. For the competition prototype the allow-list will contain only what the organisers' instructions authorise. Test: a sitemap URL not on the allow-list is never fetched.

## 8. Source resolution model (design)

**Metadata per document:** source type (Schedule of Charges / T&C / product page / FAQ / circular or notice / blog / legacy PDF), product family and variant(s), customer cohort or applicability (e.g. new sourcing, existing holders, region/branch category where stated), effective-from, expiry, superseded-by, status (current, marked discontinued, withdrawn, unknown), precedence rank, version and last-verified. Extracted from URL path, PDF headers and dates, and explicit markers, each with a confidence; low confidence → status "unknown"; an admin can confirm or override (audited).

**Resolution steps:** scope the question (variant, cohort; ask if unclear) → keep documents whose variant and cohort match → keep what is in force today, preferring a superseding document for the same variant and cohort → apply the bank-approved precedence table (default proposal: official schedule/T&C, then product page, FAQ, blog) → test for conflict.

**Conflict definition:** two applicable documents conflict only if variant, cohort and effective period overlap and the stated value for the same fact differs. Otherwise the difference is labelled, not flagged.

| Case | Treatment |
|---|---|
| Documents for different variants or cohorts | Not a conflict. Show the matching one or ask which variant |
| "Discontinued for incremental sourcing" | Marker only. Keep and label. The marker alone does not establish whether terms apply to existing customers; the bank must confirm, so the answer carries that caveat and does not assume either way |
| Superseded by a document for the same variant and cohort | Newer wins; old one labelled and kept for history |
| Legacy path (e.g. /old/) with no clear status | Status unknown: held for review; answer with caveat or ask a clarifying question |
| Genuine conflict | Show both sources with dates and links, route to the official channel, flag for review |

The system informs; it does not rule on legal validity. Observed markers come from S4 and are examples, not a finding about any specific product's current terms.
