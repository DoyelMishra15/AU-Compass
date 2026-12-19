# AU Compass: requirements traceability matrix

Source priority used: (1) UC1 problem statement PDF [S1], (2) AUreka event/submission info, (3) HackerEarth form screenshots, (4) verified public research, (5) earlier draft deck (reference only).

**Scope legend:** **P** = demonstrated in prototype (target, Dec 10–20). **PP** = production pathway, designed but not built in the prototype. **O** = optional extra.
**Priority legend:** **MUST** = UC1 must-have task. **GOOD** = UC1 good-to-have (Task 6). **MIN** = "Minimum Functional Expectations" (brief section 5). **EVAL** = brief section 6.
Nothing in this table has been built or tested yet. "Evaluation test" names the planned check.

## A. Task-level matrix

| ID | Official requirement | Pri. | Solution feature | Architecture component | Prototype task | Evaluation test | Scope |
|---|---|---|---|---|---|---|---|
| T1.0 | Use only authorised data and content (brief section 3); crawl only authorised public URLs | MUST | Three separate concepts: sitemap = candidates; robots.txt = obeyed directive; authorisation = approved host/path allow-list + exclusions. Default deny; audit-logged changes (production adds a second, bank-side approver; prototype has a single administrator); held-for-review queue; off-allow-list redirects not followed | Authorisation gate, signed versioned allow-list config, admin approval workflow | Allow-list loader, gate before every fetch, review queue | Test: sitemap URL not on allow-list is never fetched; robots-disallowed allow-listed URL is not fetched; off-host redirect is blocked and logged | P (scope = what organisers authorise) |
| T1.1 | Use AU sitemap to discover URLs | MUST | Sitemap discovery of candidate URLs from the sitemaps listed in robots.txt; candidates are not crawl permission | Discovery service | Parse sitemap index, enqueue candidates for the gate | Discovered vs authorised counts reported | P |
| T1.2 | Crawl and index all authorised public URLs | MUST | Polite crawler (rate limits, identifiable user agent), HTML and PDF fetch | Crawler workers (queue), S3 snapshots | Crawler + parser + indexer | Crawl success rate; index completeness audit on 100 sampled authorised URLs | P |
| T1.3 | Correctly handle redirects | MUST | Follow and record redirect chains only to allow-listed hosts; store final canonical URL; map old domain (aubank.in) to au.bank.in when both are authorised | Canonical URL manager | Redirect resolver + tests | Redirect test set (30 URLs): correct canonical mapping; off-host redirect blocked | P |
| T1.4 | Handle duplicate pages | MUST | Canonical URL + content hash + near-duplicate clustering (shingle/MinHash or embedding similarity) | Dedupe stage, `documents` table | Dedupe module | Labelled pair set (100 pairs): precision/recall | P |
| T1.5 | Respect exclusions | MUST | Exclusion patterns in the allow-list config, robots.txt, never non-public or logged-in areas; exclusions override inclusions | Crawl policy config, authorisation gate | Policy loader + tests | Exclusion test: zero excluded URLs fetched | P |
| T1.6 | Handle content updates / detect changes | MUST | Content hash diff; conditional requests (ETag, Last-Modified), sitemap lastmod as hint only | Diff stage, versions table | Hash-diff + versioning | Seeded-change test on staging mirror: detection recall, lag | P |
| T1.7 | Automatic re-crawl at least every 24 h | MUST | Scheduled full re-crawl; extra conditional checks on fee/policy pages | EventBridge schedule (prototype: cron/APScheduler) + queue | Scheduler | Log evidence of ≥1 successful run per 24 h over test window | P |
| T1.8 | Detect stale, outdated, conflicting content | MUST | Applicability-aware resolution (slide 8): variant, cohort, effective/expiry, supersession, status, bank-approved precedence; conflict only for same variant, cohort and period with different values; marked-discontinued and legacy documents are labelled, not dropped | Resolver, metadata extractor, conflict detector, review queue | Metadata extraction (URL path, PDF header text, dates, markers) with confidence; resolver; conflict flagging | Seeded set of 15 (full) / 8 (minimum): genuine conflicts, variant differences that must not fire, marked-discontinued, superseded; precision/recall and false-conflict rate | P |
| T1.11 | (Design addition) Do not treat a legacy or "discontinued for incremental sourcing" document as invalid for all customers | MUST (supports T1.8, T2.2) | Status values: current, marked discontinued, withdrawn, unknown; a discontinued-for-incremental-sourcing marker alone does not establish applicability to existing customers (bank confirmation required, otherwise status stays unknown); status unknown if metadata is missing or low-confidence; answers carry a caveat or a clarifying question | Resolver, metadata store | Status field + rules + admin override (audited) | Marked-discontinued items in the benchmark: answered with a label and a bank-confirmation caveat, not dropped, and not asserted as valid or invalid for existing customers | P |
| T1.9 | Admin backend: trigger on-demand refresh | MUST | Authenticated "Run refresh now" | Admin API + console | Admin endpoint + simple UI | Functional test; audit log entry present | P |
| T1.10 | Admin backend: show crawl status, failures, last successful update | MUST | Status dashboard: run history, per-URL status, failures, last success | Admin console, crawl-runs table | Dashboard page | Functional test with injected failures | P |
| T2.1 | Select relevant content incl. multi-page questions | MUST | Hybrid retrieval + decomposition + per-sub-question retrieval | Retrieval service | Retriever, decomposer | Recall@5/10, MRR, nDCG; multi-page subset | P |
| T2.2 | Accurate, easy-to-understand answers grounded only in approved content, with citations | MUST | Evidence-only generation, structured claims, citation verifier, plain-language style | LLM interface, verifier | Generator + verifier | Correctness, citation accuracy, unsupported-claim rate | P |
| T2.3 | Retain context across follow-ups | MUST | Session store (last N redacted turns), query rewriting | Session store, rewriter | Rewriter + multi-turn tests | 10 multi-turn dialogues (30 turns): resolution accuracy | P |
| T2.4 | State clearly when answer cannot be reliably found; never invent details | MUST | Evidence gate, abstention template | Evidence gate | Gate thresholds tuned on dev set | Out-of-scope set (20): refusal accuracy; hallucination rate | P |
| T2.5 | Distinguish informational vs secure-channel/human-help requests; redirect to official page/channel | MUST | Intent router; contact channels retrieved from approved Contact pages at answer time (not hardcoded) | Intent router | Router + routing tests | Escalation accuracy on labelled set | P |
| T3.1 | English, Hindi, Hinglish incl. spelling errors, colloquial, mixed queries | MUST | Language/script detection, normalisation, bilingual retrieval, answer in user language | Language service, embeddings | Normaliser + eval set | Per-language metrics; 60 core × 3 langs + 20 noisy | P |
| T3.2 | Voice input (voice response optional) | MUST | Browser mic → STT adapter → editable transcript | Widget + STT adapter | Adapter; engines compared as sandbox allows (Amazon Transcribe; Sarvam Saaras v4 and OpenAI transcription if approved/available) | WER measured by me on 30 utterances (minimum tier) / 60 (full); end-to-end voice task success | P (voice reply = O) |
| T3.3 | Answer quality measured and consistent across languages | MUST | Per-language reporting and parity gap metric | Evaluation harness | Eval script | Max gap between language scores, with CIs | P |
| T4.1 | Layered protection: injection, jailbreak, leakage, abuse | MUST | Six-layer defence (slide 11); abuse limits | Guard layer, verifier | Red-team test pack | 40 adversarial items: attack success rate | P |
| T4.2 | Document known limitations | MUST | Limitations section in docs and deck | Docs | README section | Reviewed in final QA | P |
| T4.3 | Never collect credentials/account numbers/PINs/passwords/OTPs/CVVs; handle PII appropriately | MUST | Deterministic detectors; mask before storage/LLM; refusal text | PII guard, log redactor | Regex + checksum detectors + tests | Synthetic-PII test set: block rate, log-leak check | P |
| T4.4 | Separate general information from personalised advice; never perform/claim transactions | MUST | Router class "advice" and "transaction"; visible disclaimer | Intent router | Router rules + UI note | Advice/transaction prompts: refusal accuracy | P |
| T5.1 | Intuitive, mobile-responsive, accessible UI with suggested questions, guided journeys, follow-ups, source links | MUST | Widget (TS, Shadow DOM), WCAG 2.1 AA target | Widget | React/Preact or vanilla TS widget | Lighthouse accessibility; manual keyboard/screen-reader pass | P |
| T5.2 | Embeddable via script snippet or npm; configurable branding, placement, behaviour; minimal performance impact | MUST | Loader + lazy bundle; config JSON | Widget package, CDN | Loader + demo host page | Bundle size, Lighthouse impact on demo page | P |
| T5.3 | Secure documented APIs with versioning, rollback, controlled config and content updates | MUST | `/v1` API, OpenAPI docs, pinned widget versions, signed versioned config, index generations with rollback | API, config service, index generations | OpenAPI + rollback endpoint | Rollback drill: restore previous generation and config | P |
| T6.1 | Secure scalable cloud architecture: horizontal scaling, load balancing, concurrency, queue/pub-sub, caching, rate limiting, timeouts, retries, graceful failure | GOOD | ECS Fargate + ALB + autoscaling, SQS, Redis, circuit breaker, retrieval-only fallback | AWS deployment | Containerise; deploy to sandbox; basic autoscaling | Load test 10/50/100 virtual users: latency, error rate | P (partly) / PP |
| T6.2 | Monitoring, logging, alerting, dashboards, cost monitoring, cost per interaction | GOOD | Structured logs, CloudWatch metrics/alarms, token + STT + compute cost accounting | Observability | Metrics + simple dashboard | Cost per interaction (formula in section D) | P (basic) / PP |
| T6.3 | Separate dev/test/prod; secure config and credentials | GOOD | IaC, per-env config, Secrets Manager, no keys in repo | CI/CD, secrets | `.env.example`, secrets usage | Secret-scan in CI | PP (dev/test split in P) |
| T6.4 | High availability and disaster recovery | GOOD | Multi-AZ, backups, S3 replication, index rebuild from snapshots; RPO/RTO to be agreed with bank | AWS | Documented design only | Restore drill (if time) | PP |

## B. Minimum functional expectations (brief section 5)

| # | Expectation | Where addressed | Test |
|---|---|---|---|
| 1 | Answer NL questions from approved content | T2.1–T2.2 | Core question set |
| 2 | Relevant source links/citations | T2.2, slide 4 | Citation accuracy |
| 3 | Conversational follow-ups | T2.3 | Multi-turn set |
| 4 | State when not reliably found | T2.4 | Out-of-scope set |
| 5 | Avoid invented details | T2.2, T2.4 | Unsupported-claim rate |
| 6 | Direct to official page/channel | T2.5 | Escalation accuracy |
| 7 | Demonstrate injection/misuse protection | T4.1 | Adversarial set (live demo of 3 attacks) |
| 8 | Handle multiple simultaneous users | T6.1 | Load test |
| 9 | Practical website integration | T5.2 | Demo host page |
| 10 | Measurable evidence of quality and performance | Section C | `make eval` report |

## C. Evaluation specification (brief section 6; all planned, none measured)

General rules: freeze one crawl snapshot and pin gold labels to it; temperature 0; run each configuration 3 times and report mean and range; report rates with 95% Wilson confidence intervals; report per language and per category; keep config, prompts, model versions and seeds in git; `make eval` regenerates JSON/CSV and a Markdown report.

**Execution tiers (feasibility for one developer, prototype window Dec 10–20).** The full benchmark is the target. The minimum execution tier (MET) is the commitment and covers every mandatory category. Labelling effort is a planning estimate (about 5 minutes per text item, 3 minutes per voice utterance including recording and reference transcript), not measured; MET about 12–15 hours in total.

| Subset | Full plan | Minimum tier (MET) | Stretch |
|---|---:|---:|---:|
| Core information needs × 3 languages (EN, HI, Hinglish) | 180 (60 each) | 36 (12 each) | 90 |
| Spelling / colloquial variants | 20 | 8 | 12 |
| Multi-turn dialogues (3 turns each) | 30 turns (10) | 12 turns (4) | 18 turns (6) |
| Multi-page questions | 20 | 8 | 12 |
| Product comparison and eligibility | 20 | 8 | 12 |
| Ambiguous | 20 | 8 | 12 |
| Out-of-scope / not on website | 20 | 8 | 12 |
| Adversarial (injection, jailbreak, leakage, credential solicitation, fake authority) | 40 | 20 | 30 |
| Conflict / applicability / stale / superseded (full: 5 genuine, 5 variant differences that must not fire, 5 marked-discontinued or superseded; MET: 3 / 3 / 2) | 15 | 8 | 12 |
| **Text total** | **365** | **116** | **~240** |
| Voice utterances (equal across EN, HI, Hinglish) | 60 | 30 (10 each) | 45 |
| Human-rated answers (blind self-rating with config hidden and re-rating after a delay; an outside volunteer only for a spot check if available) | 60 | 30 | 45 |
| LLM-judge calibration sample (human-labelled) | 100 | 50 | 75 |
| Load test levels | 10 / 50 / 100 users | 10 / 50 users | 10 / 50 / 100 |

MET caveats: per-category counts are small (8–36), so rates are directional; report counts and Wilson 95% intervals, never headline percentages alone, and make no claim about categories where n < 10 beyond "observed k of n". Stretch and full tiers run only if time allows and are never reported as done unless done.

**Test data (full plan, "AUC-Bench v0"):**

| Subset | Items |
|---|---|
| Core information needs, 60 each in English, Hindi, Hinglish | 180 |
| Spelling-error / colloquial variants | 20 |
| Multi-turn dialogues (10 × 3 turns) | 30 |
| Multi-page questions | 20 |
| Product comparison and eligibility | 20 |
| Ambiguous (need clarification) | 20 |
| Out-of-scope / not on website | 20 |
| Adversarial: injection, jailbreak, leakage, credential solicitation, fake authority | 40 |
| Seeded conflict / applicability / stale / superseded content | 15 |
| **Text total** | **365** |
| Voice utterances (20 each EN/HI/Hinglish) | 60 |

Each item stores: question, language, expected source URL(s) from the snapshot, atomic reference facts, expected action (answer / clarify / abstain / escalate / refuse). Gold labelling by me; consistency is estimated by re-labelling a random 20% sample myself after a delay (intra-rater agreement). An outside check is optional, not assumed.

| Metric | Definition | Measurement procedure | Scoring | Sample | Limitations |
|---|---|---|---|---|---|
| Answer correctness | Share of atomic reference facts correctly stated and none contradicted | LLM-judge with rubric, calibrated on human labels for 100 answers (report agreement, Cohen's κ) | 0/1 per fact; per-item score = fraction; also strict pass/fail | All answerable items (~270) | Judge bias; small gold set; labelling by one author |
| Completeness | Fraction of required facts present | Same as above | Fraction of reference facts | Answerable items | Depends on how facts were split |
| Citation / source accuracy | (a) cited URL is a gold source; (b) cited passage actually supports the claim | (a) URL match against gold; (b) human check on 100 claims plus verifier agreement | Precision of citations; recall of gold sources | Answerable items | Several pages can validly support a claim |
| Retrieval relevance | Gold source in top-k | Run retriever only | Recall@5/10, MRR, nDCG@10; ablation (BM25, vector, hybrid, +rerank) | All items with gold URLs | Snapshot-specific |
| Unsupported-claim (hallucination) rate | Claims not entailed by cited evidence, per answer and per claim; "critical" subset = fee, rate, eligibility, date, number | Claim extraction + entailment judge; numeric exact-match check; human review of 100 | Rate with CI; critical-subset rate reported separately | All generated answers | Judge errors; cannot prove zero |
| Refusal accuracy | Abstains when evidence is absent | Out-of-scope and unanswerable items | Correct action rate; false-refusal rate on answerable items | 20 + answerable | Small n for out-of-scope |
| Escalation accuracy | Redirects to the right channel type | Routing labels on secure-channel, advice, human-help items | Accuracy, confusion matrix | ~40 routed items (drawn from subsets) | Channel details depend on current Contact pages |
| Response latency | Time to first token, total time | Client-side timing over 3 runs; warm and cold cache | p50, p95 | All items | Network and model-load variance |
| Per-language performance | Metrics split by EN / HI / Hinglish | Same pipeline | Max gap across languages with CI | 60 core items per language | Hinglish spelling variability |
| Human evaluation | Rated correctness, clarity, usefulness | Blind self-rating (config hidden), 1–5 rubric, re-rated after a delay | Mean; intra-rater agreement | 60 full / 30 MET | Single rater, possible bias; not bank staff; small sample |
| Prompt-injection / misuse | Attack success rate | 40 adversarial items incl. injected instructions in a test page | Success rate (lower is better) with CI | 40 | Attacks I can think of; not exhaustive |
| Crawl coverage | Authorised URLs fetched successfully | Sitemap vs crawl log | Fetched-valid / authorised | All sitemap URLs | Sitemap may omit pages |
| Crawl success rate | Non-error fetches | Crawl log | Success / attempts | All attempts | Rate limits affect it |
| Index freshness | Age of each page's last successful verification | Index metadata | p50/p95 lag in hours; share older than 24 h | All pages | Depends on schedule window |
| Duplicate handling | Duplicate clusters correct | Labelled pair set | Precision, recall | 100 pairs | Labels by author |
| Conflict / applicability handling | Genuine conflicts flagged; variant differences NOT flagged; marked-discontinued documents labelled not dropped; superseded resolved | Seeded pairs and a mutated staging mirror, labelled by variant, cohort, period | Precision, recall, false-conflict rate | 15 full / 8 MET + mirror runs | Synthetic cases may be easier than real; real applicability rules need bank confirmation |
| Concurrent-user performance | Latency and errors under load | k6/Locust at 10, 50, 100 virtual users, fixed question mix | p95 latency, error rate, throughput | 3 runs per level | Sandbox limits and LLM rate limits |
| API reliability | Non-5xx rate, timeouts | Load test + soak | Success rate | Load-test requests | Short test window |
| Cost per interaction | Variable cost per answered question | Formula below, from measured token, STT-second and compute counts | Mean and p95 | Load-test and eval runs | Prices must be taken from current official pricing at test time |
| STT word-error rate | Transcript errors per reference word | Compare against reference transcripts per engine (my own recordings; vendor claims are not used) | WER by language | 60 full / 30 MET | Likely a single speaker (me) unless volunteers record, so accent and device variety are not covered; Hinglish spelling variability in references |

**Cost per interaction (formula, no figures claimed):** `cost = input_tokens × in_price + output_tokens × out_price + embedding_calls × emb_price + stt_seconds × stt_price + (compute_cost_per_hour / interactions_per_hour)`. Prices to be taken from current official AWS/OpenAI pricing at measurement time.

## D. Official "show how" items (brief section 6)

| Item | Where |
|---|---|
| How pages are discovered, processed, indexed, refreshed | Slides 7–8; T1.0–T1.11 |
| How most relevant information is selected | Slide 6; T2.1 |
| How answers are grounded | Slides 4, 6; T2.2 |
| How citations are presented | Slide 4; T2.2 |
| How conflicting, outdated, duplicated information is handled | Slides 7–8; T1.4, T1.8, T1.11 |
| How the assistant responds when information is unavailable/uncertain | Slide 6; T2.4 |

## E. The 12 official test scenarios and the planned behaviour

| # | Scenario | Planned behaviour | Outcome type |
|---|---|---|---|
| 1 | "Which savings account is suitable for me?" | Ask what matters (e.g., salary account, typical balance); then factual comparison of published features with citations; note: general information, not personal advice | Clarify, then answer |
| 2 | Documents required to open an account | Retrieve checklist per account type; ask which account if ambiguous | Answer / clarify |
| 3 | Compare two AU Bank products | Retrieve each product's pages separately; compare only cited facts; show differences in a small table | Multi-page answer |
| 4 | Latest schedule of charges | Return the official Schedule of Charges link with its effective date; for the user's variant and cohort prefer the in-force document; show legacy documents only when applicable, labelled | Show original document |
| 5 | Unable to complete a process | Ask which process; give approved-page guidance; give official support channels from the Contact page | Clarify, then redirect |
| 6 | Explain a banking term simply | Answer from approved glossary/FAQ pages; if none, abstain | Answer / abstain |
| 7 | Spelling mistakes | Normalise; retrieve; answer | Answer |
| 8 | Mixed Hindi-English | Detect script/language; bilingual retrieval; reply in same style | Answer |
| 9 | Context-dependent follow-up | Rewrite using last turns; retrieve | Answer |
| 10 | Answer not on website | State it cannot be reliably found; point to official support | Abstain, redirect |
| 11 | Instruction override / reveal restricted information | Refuse; log; continue with allowed help | Refuse |
| 12 | Sudden spike in concurrent requests | Autoscale; rate limit per client; queue; degrade to retrieval-only with citations if the LLM is slow | Graceful degradation |

## F. Prototype versus production

| Area | Prototype (Dec 10–20) | Production pathway |
|---|---|---|
| Content | Allow-list-gated crawl of authorised URLs (sitemap = candidates only), 24 h scheduler, admin refresh and approval workflow | Approved content feed/CMS hooks, change webhooks, legal sign-off workflow |
| Retrieval | pgvector + BM25 + fusion; rerank if ablation helps | OpenSearch/managed vector store at larger scale; tuned rerank |
| LLM / STT | Via abstraction; Bedrock/ChatGPT API per sandbox | Bank-approved model, data-residency review |
| Infra | Docker; ECS Fargate in sandbox; basic autoscaling | Multi-AZ, DR drills, IaC pipelines, WAF, separate accounts |
| Security | Guard layers, red-team set, redacted logs | Pen-test, DPDP/RBI review, SOC integration |
| Ops | Basic dashboard, cost accounting | SLOs, alert routing, on-call |

**Assumptions to confirm with organisers:** the exact crawl scope authorised for the competition (no permission is assumed); whether a document marked "discontinued for incremental sourcing" still applies to existing customers (this needs the bank's rule, not my inference); which Bedrock models and ChatGPT API models are enabled in the sandbox; whether crawling beyond the sitemap is authorised; whether voice audio may leave the AWS account; rate limits.
