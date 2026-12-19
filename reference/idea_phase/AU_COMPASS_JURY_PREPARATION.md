# AU Compass: jury preparation

Written so you can defend every line. Rule: never claim anything is built, tested or measured unless it is. Until the prototype exists, say "proposed" or "planned".

## 1. 60-second introduction

"I'm Doyel Mishra, a B.Tech CSE student at C.V. Raman Global University, and I'm participating as an individual, so everything here is my own design and my own plan. AU Bank's website has over 3,000 pages, and customers struggle to find the right information. I looked at the public site: the domain moved, fee information sits in PDFs including old ones, and the same topic appears on several kinds of pages. So the real problem is finding the right, current answer and proving where it came from. AU Compass is a conversational search assistant that answers in English, Hindi or Hinglish, by text or voice, only from approved AU Bank content, with citations that are checked before the answer is shown. If it can't find reliable evidence, it says so and points to the right official channel. A Python backend does the work, a small widget embeds in the existing site, and a crawler refreshes the knowledge at least every 24 hours. I've designed a reproducible benchmark so results will be measured, not claimed."

## 2. Three-minute script (matches the slide notes)

1. **Cover (15 s):** "I'm Doyel Mishra. AU Compass is my proposal for UC1: every factual answer must be supported by approved AU Bank content with a verifiable citation, or the assistant abstains. This is an idea-phase proposal; nothing is built or measured yet."
2. **Problem (20 s):** "Over 3,000 pages; customers struggle. On the public site I saw a domain migration, legacy fee PDFs, and fees described on several page types, which may apply to different variants and customers. So the problem is the right and current answer, with proof."
3. **Customers (10 s):** "These are archetypes mapped to the official scenarios: documents to open an account, which account suits me, what to do when stuck. They need plain language, their own language, voice, and honesty."
4. **Product (15 s):** "Text, voice or suggested questions. Answers come back in the same language with numbered citations and the matching passage. If it can't find the answer it says so. Suitability questions get factual comparison, not advice."
5. **Differentiation (15 s):** "Many systems retrieve text. Mine verifies citations at claim and number level, has rules for which source wins, and is operated as a product. AU already has auro and WhatsApp Banking; I don't know their internals, so I don't compare against them."
6. **Workflow (20 s):** "Screen the input, detect language and intent, rewrite and split, retrieve, check the evidence, generate only from evidence, verify citations, then answer, clarify, abstain or redirect."
7. **Refresh pipeline (20 s):** "Sitemap discovery, redirects and canonical URLs, dedupe, PDF tables, hash diff, new index generation promoted atomically, rollback possible. Full re-crawl at least every 24 hours; an authenticated admin console triggers refreshes and shows failures and last success."
8. **Architecture (15 s):** "FastAPI core, pgvector plus keyword search, an LLM interface for Bedrock or ChatGPT API, thin TypeScript widget, AWS path with Fargate, queue, cache and monitoring. Solid boxes are prototype targets; outlined ones are production pathway."
9. **Language and voice (15 s):** "Voice is in the MVP. Transcript is editable. I'll pick the speech engine by measured word-error rate; I won't claim Hinglish accuracy before that."
10. **Security (15 s):** "Six layers; credentials never collected; no transactions; no defence is jailbreak-proof, so I measure attack success rate."
11. **Evaluation (15 s):** "The full plan is 365 text items and 60 voice utterances; my committed minimum is 116 and 30, covering every category. Frozen snapshot, three runs, my own blind re-rating, confidence intervals. No results yet."
12. **Value and plan (15 s):** "Value is hypotheses with a pilot method. As a solo participant I cut scope rather than add people: must-haves first; reranker, voice replies, DR, a second speech engine and the full benchmark are first to defer."

## 3. Ten likely technical questions

1. **Why hybrid retrieval, not just vectors?** Embeddings capture meaning but blur exact terms like fee or product names; keyword search (BM25) catches those. Hindi and Hinglish need the semantic side. I combine both with rank fusion and test the combination in an ablation (BM25 only, vector only, hybrid, hybrid + rerank), so the choice is evidence-based.
2. **How do you stop hallucinations?** Three layers. The model only sees retrieved passages. It must output claims with evidence IDs. A verifier checks each claim against its passage, and every number or currency value must appear in the cited text. If evidence is weak, the evidence gate makes it abstain. I cannot promise zero; I will measure the unsupported-claim rate with confidence intervals.
3. **How are citations verified?** Evidence IDs must exist and belong to the retrieved set; excerpt text is shown from the stored chunk, not model-written; numbers are matched exactly; an entailment check (LLM judge) handles the rest. Check on a human-labelled sample to report agreement.
4. **How does the 24-hour refresh work?** A scheduler enqueues a crawl from the sitemaps; workers fetch with conditional requests; changed pages are re-parsed and re-embedded; a new index generation is built and promoted atomically. Failures are logged and retried; the admin console shows status and last success.
5. **How do you detect duplicates and conflicts?** Duplicates: canonical URL, content hash, near-duplicate clustering. Conflicts are tested only after applicability: I filter by product variant, customer cohort and dates, then apply a bank-approved precedence table. A conflict exists only if the same variant, cohort and period give different values. Different variants are not conflicts, and a document marked "discontinued for incremental sourcing" is labelled, not discarded, because the marker alone does not tell me whether its terms still apply to existing customers; that needs the bank's confirmation, and I never assume it either way. Semantic contradiction detection is a stretch goal; I will test seeded cases (genuine conflicts, variant differences that must not fire, marked-discontinued, superseded) and report precision and recall.
6. **How will Hinglish work?** Detect script and language, normalise spelling, rewrite to a canonical English query as well, retrieve with both, and answer in the user's style. Quality is measured per language; embeddings may be weaker on romanised Hindi, which is a stated risk.
7. **Which speech engine?** I'll test Amazon Transcribe, Sarvam Saaras v4 (their current documented model; Saarika v2.5 is deprecated) and OpenAI transcription if available. AWS documents Hindi and Indian English and multi-language identification; Sarvam documents code-mixed output modes, which is vendor documentation, not my result. I choose by word-error rate on 60 utterances and keep the engine replaceable.
8. **How do you handle prompt injection from web pages?** Page text is untrusted data, delimited and never placed in the instruction channel; instruction-like text is neutralised; the output verifier and the claims format limit what injected text can make the model say; I test with a page seeded with injected instructions.
9. **How does it scale?** Stateless FastAPI containers behind a load balancer with autoscaling; cache for repeated questions; queue for ingestion; rate limits, timeouts and retries; if the LLM is slow, fall back to retrieval-only results with citations. I'll load-test 10/50/100 virtual users and report what I measure.
10. **Why Python with a JavaScript widget?** Python is where retrieval, evaluation and AI libraries are strongest and where I can explain and debug everything. The widget must run in the browser, so it is TypeScript, kept thin: it only renders and calls the API.

11. **Is it allowed to crawl the site?** The sitemap only lists candidate URLs and robots.txt is a technical directive; neither is permission. I crawl only what the organisers or the bank authorise through an explicit host/path allow-list with exclusions, default deny, an audit log, and in production a second, bank-side approver (in the prototype I am the only administrator). I have not been granted any permission yet; for the prototype I will use the scope the organisers authorise.
12. **Is the benchmark achievable by one person?** The full plan (365 text, 60 voice) is the target, not the promise. The committed minimum tier is 116 text items and 30 voice utterances covering every mandatory category, with an estimated 12–15 hours of labelling and recording (a planning estimate I have not measured). Results will be directional, shown with counts and confidence intervals.

13. **You are one person. How will you deliver all this?** I won't promise all of it. I've ordered the work (allow-list, crawler and index first; then retrieval, answers and verifier; then languages, voice, widget and admin; then the minimum-tier benchmark and security tests; then load test and docs), and defined cut-lines: the reranker, voice replies, DR, a second speech engine and the full 365/60 benchmark go first. Everything is my own responsibility, so I choose scope to match what one person can finish and test. Anything not finished will be reported as not done.
14. **Who will review your labels and answers?** Only me, so I use blind re-rating after a delay to estimate my own consistency, and I state that a single rater is a limitation. If an outside volunteer is available I will use them for a spot check, but the plan does not depend on that.

## 4. Ten likely banking and business questions

1. **Will it give financial advice?** No. Suitability questions get a factual comparison of published features and a visible note that this is general information. Personal recommendation requests are routed to official channels.
2. **What if it gives a wrong fee?** The fee must come from a cited passage with an exact number match, with the document's effective date shown. If sources conflict or are old, it flags that and links the official document. Errors are logged for review; the pilot includes weekly human audits.
3. **How does it handle customer data?** It never asks for credentials, OTPs, PINs, CVVs or account numbers; detectors block and mask them before storage or any model call. Logs are redacted with a retention policy. It doesn't access accounts.
4. **Why would AU Bank adopt it when it has auro?** I don't know auro's internals, so I don't compare. AU Compass targets a specific gap: answers grounded in current website content, cited, refreshed daily, multilingual, with a benchmark. It could complement existing channels and route to them.
5. **What is the business value?** Hypotheses, not results: faster discovery, more successful searches, consistent traceable answers, correct routing, content-gap visibility. I'd measure each against a baseline in a controlled pilot.
6. **How would a pilot run?** Baseline current search; opt-in widget on selected pages; phased exposure; redacted aggregated analytics; weekly human audit; go/no-go on gates agreed upfront.
7. **How does it fit RBI expectations?** The design is informed by RBI's FREE-AI principles (trust, accountability, explainability): citations, audit logs, human fallback. I'm not claiming compliance; a real deployment needs the bank's compliance and security review.
8. **How does it help less digitally literate customers?** Voice input, Hindi/Hinglish, short plain-language answers, an "Explain simply" option, suggested questions, accessible UI targeting WCAG 2.1 AA.
9. **How is the content kept consistent with what compliance approves?** It crawls only an explicit approved allow-list (a sitemap lists candidates but is not permission, and robots.txt is obeyed), tracks versions and effective dates, and lets admins trigger refreshes and review flagged conflicts. In production an approved-content feed would replace crawling.
10. **What does it cost per interaction?** I'll report measured cost from token counts, speech seconds and compute using current official prices. I won't quote a figure before measuring.

## 5. Four hard questions

- **Scalability:** "What if 10,000 people ask at once?" Honest answer: I'll demonstrate concurrency at the levels my sandbox allows (10/50/100 virtual users) and report limits. The architecture is horizontally scalable (stateless containers, queue, cache, rate limits, retrieval-only fallback), but I will not claim a throughput number I haven't measured. LLM provider rate limits are the likely bottleneck, which caching and fallback address.
- **Security:** "Can it be jailbroken?" Possibly. No defence is jailbreak-proof; Bedrock's prompt-attack filter is described as probabilistic. My defence is layered and I report attack success rate on 40 adversarial items. Because answers are limited to cited evidence and the assistant cannot perform actions, the blast radius is small.
- **Hallucination:** "How do you prove zero hallucination?" I don't. I report the measured unsupported-claim rate with a confidence interval, with a separate rate for critical claims (fees, rates, eligibility, dates), and I show examples of failures.
- **Freshness:** "How do you know the page didn't change an hour ago?" At least a daily re-crawl plus conditional checks on fee and policy pages; each answer shows the document's effective date and the last-verified time; stale content is flagged. A change inside the refresh window is a stated limitation; production would use content-change hooks.

## 6. Why this is not just another RAG chatbot

A plain RAG chatbot retrieves and generates, with citations attached afterwards. AU Compass differs in four testable ways: (1) claims must reference evidence IDs and are verified, including exact numbers; (2) retrieval is governed by source authority, effective date and conflict rules, not only similarity; (3) the knowledge base is operated: sitemap discovery, redirects, dedupe, hash-diff refresh, generations with rollback, admin console; (4) behaviour is gated by a benchmark covering languages, adversarial cases and abstention. Any of these could be dropped by a naive RAG demo; they are what a bank would need.

## 7. How the design meets the UC1 must-haves

See the traceability matrix. Short form: Task 1 (slides 7–8), Task 2 (slides 4, 6), Task 3 (slide 10), Task 4 (slide 11), Task 5 (slides 4, 8), evaluation (slide 12), Task 6 good-to-have (slide 9). Every requirement has an ID, planned test, and prototype/production scope.

## 8. How Python and the bank's website coexist

The website is untouched. It loads one script tag (or npm package) that mounts a Shadow DOM widget. The widget calls a versioned REST API (`/v1`) served by Python/FastAPI. All retrieval, language handling, safety and generation happen in Python. JavaScript only renders the UI and records audio. If the widget fails to load, the site is unaffected.

## 9. Honest status

| Category | Items |
|---|---|
| **Proposed (designed, not built)** | Everything in the deck, including the allow-list workflow and applicability model |
| **Will be built in the prototype (Dec 10–20)** | Crawler, index, hybrid retrieval, grounded answers and verifier, router, EN/HI/Hinglish handling, voice input, widget, admin console, minimum-tier benchmark harness (116 text, 30 voice), security tests, basic AWS deployment and load test |
| **Possibly deferred** | Reranker, voice replies, DR, second speech engine, full 365/60 benchmark, semantic conflict detection |
| **Not tested / unverified** | Hinglish speech accuracy, sandbox model availability, JS-rendered pages, any metric |
| **Needs bank/organiser approval** | Crawl allow-list (no permission granted yet), precedence table, applicability of marked-discontinued documents to existing customers (needs bank confirmation), real website integration, data residency |
| **Context, not AU Compass progress** | Your earlier projects (e.g. CareerLens AI); do not present them as AU Compass work |
| **Participation** | Individual participant: every responsibility is yours; say "I", not "we" |

## 10. Rehearsal tips

- If asked for a number you haven't measured, say: "I haven't measured that; here is how I will."
- If asked about auro's internals: "I don't know them; I looked only at public pages."
- Keep the demo script to three moments: a cited answer, an abstention, an injection refusal.
