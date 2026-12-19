# AU Compass: HackerEarth Idea Phase submission (final)

Idea Phase window closes **Dec 9, 2026, 11:59 PM IST**. You upload and submit yourself.

## Field 1: Title
**AU Compass — AI-Powered Conversational Banking Search Assistant**

Kept unchanged. It names the product, the domain and the UC1 theme, and "Compass" fits the job (finding direction in 3,000+ pages).

## Field 2: Description (paste the block below; formatting uses bold, bullets and links only, all supported by the editor)

---

**The problem**

AU Bank's website has more than 3,000 live pages covering products, services, fees, policies, eligibility, FAQs and regulatory disclosures, and customers struggle to find the right information. Public pages show why this is hard: the site moved from aubank.in to au.bank.in; fee information sits in PDFs, including legacy variants and one marked "discontinued for incremental sourcing"; and the same topic (for example fees) appears in the Schedule of Charges, product pages and dated blog posts. The marker alone does not establish whether the terms still apply to existing customers; that needs the bank's confirmation, so the answer depends on product variant, customer cohort and date, not on recency alone. In banking, a wrong or inapplicable fee, rate or eligibility answer erodes trust, so the answer must be right, applicable, current and verifiable.

**Who it is for**

Customers and prospects with varying digital and financial literacy, including Hindi-first and Hinglish speakers and people who find typing hard. Secondary beneficiaries: support teams and the content and compliance owners who maintain the website.

**The solution**

AU Compass is an evidence-first conversational search assistant that embeds in the existing AU Bank website. A customer types, speaks, or taps a suggested question. AU Compass retrieves passages from approved AU Bank content, composes a short answer in the customer's language, and cites the exact source pages. If reliable evidence is missing, it says so and points to the right official page or support channel. It never invents products, rates, charges, policies or commitments.

**What makes it different from a generic RAG chatbot**

- **Verified citations:** the model must output claims tied to evidence IDs. A verifier checks each claim, and every number, against the cited passage before the answer is shown.
- **Applicability, authority and conflict rules:** every document carries source type, product variant, customer cohort, effective and expiry dates, supersession, status and a bank-approved precedence rank. A legacy or marked-discontinued document is labelled, never discarded for that marker alone, and applicability to existing customers is never assumed without bank confirmation. A conflict exists only when the same variant, cohort and period give different values; differing variants are not conflicts. Real conflicts are shown with both sources and routed to an official channel.
- **Operated like a product:** sitemap-driven crawling, a refresh at least every 24 hours, an admin console, and a benchmark with release gates.
- **Honest routing:** the assistant answers, asks a clarifying question, combines several pages, shows the original document, abstains, or redirects to a secure channel or human support.

**Core user journeys**

1. "What documents are required to open an account?" (answer with citations, in English, Hindi or Hinglish)
2. "Where can I find the latest schedule of charges?" (official document link with its effective date)
3. "Which savings account is suitable for me?" (clarifying question, then a factual comparison of published features; clearly not personal advice)
4. "I am unable to complete a process. What should I do next?" (clarify which process, then the right official support channel)
5. A question not answered on the website, and a prompt-injection attempt (clear "cannot be reliably found" or a refusal)

**Authorised crawling, sitemap discovery and 24-hour refresh (Task 1)**

Three different things are kept separate. The **sitemap** (AU Bank lists three in robots.txt) only lists candidate URLs. **robots.txt** is the site's technical crawler directive, which the crawler obeys. **Authorisation** is an explicit, approved host/path allow-list with exclusions; only URLs that match the allow-list and are allowed by robots.txt are fetched. Sitemap inclusion alone never grants permission. Default is deny; allow-list changes are a signed, versioned configuration and are audit-logged (production would add a second, bank-side approver; in the prototype I am the only administrator); discovered-but-unapproved URLs are held for review and never fetched; redirects are followed only to allow-listed hosts. For the prototype, only the scope the organisers authorise will be crawled; no permission has been granted yet.

Authorised pages are de-duplicated (canonical URL, content hash, near-duplicate clustering), parsed (HTML and PDFs including fee tables), cleaned and chunked with metadata, and compared by content hash with the previous version so only changed chunks are re-embedded. Each refresh builds a new index generation that is promoted atomically and can be rolled back. A full re-crawl runs at least every 24 hours, with faster conditional checks on fee and policy pages. An authenticated admin console triggers on-demand refreshes and shows crawl status, failures, held URLs and the last successful update.

**Grounded answers and citations (Task 2)**

Hybrid retrieval (semantic vectors plus keyword search, metadata filters, rank fusion, optional cross-encoder reranking) selects evidence; multi-part questions are decomposed and retrieved separately. An evidence gate checks sufficiency, authority, freshness and conflicts. The language model sees only the retrieved passages. Follow-up questions keep conversational context. Citations show the page title, link and the supporting passage.

**Multilingual and voice (Task 3)**

English, Hindi and Hinglish, including spelling mistakes and mixed-language queries. Voice input is part of the MVP through a replaceable speech-to-text adapter; the transcript is shown and editable before sending. Candidates are Amazon Transcribe (documents Hindi and Indian English, including multi-language identification for alternating streams), Sarvam Saaras v4 (documented as Sarvam's current model, with code-mixed output modes; Saarika v2.5 is deprecated and not used) and OpenAI transcription if available in the sandbox. These are vendor and cloud documentation, not my results: I will choose by the word-error rate I measure myself on English, Hindi and Hinglish utterances, and no Hinglish accuracy is claimed before that. Answer quality is measured per language to check consistency. Voice replies are an optional extra.

**Security and responsible AI (Task 4)**

Layered controls: input validation and rate limits; deterministic detectors that block and never store credentials, OTPs, PINs, CVVs, passwords and account or card numbers; prompt-injection and jailbreak screening; page text treated as untrusted data; evidence-only generation with abstention; output verification and leak filtering; RBAC and MFA admin access; redacted audit logs. General information is clearly separated from personalised advice, and the assistant never performs or claims to perform transactions. No defence is jailbreak-proof; I will measure attack success rate and document limitations.

**Interface and website integration (Task 5)**

A mobile-responsive, accessible widget (target WCAG 2.1 AA) with suggested questions, guided journeys, follow-ups, source links and voice input. It installs through a small script snippet or an npm package, with configurable branding, placement and behaviour, a lazy-loaded bundle, and no rewrite of the host site. The Python API is versioned (/v1), widget versions are pinned, and configuration is signed, versioned and rollback-able. Illustration only (placeholder URLs; real integration needs AU Bank authorisation):
`<script src="https://cdn.example/au-compass@1.js" data-api-base="https://api.example/v1" defer></script>`

**Architecture (Python-first)**

Python 3.11+, FastAPI and Pydantic are the core backend. Retrieval uses PostgreSQL with pgvector, BM25 keyword search and a multilingual embedding model chosen by benchmark. An LLM abstraction layer supports Amazon Bedrock and the ChatGPT API. JavaScript/TypeScript is used only for the thin widget. Deployment path on AWS: containers on ECS Fargate behind a load balancer with autoscaling, a queue for ingestion, caching, rate limiting, timeouts, retries and graceful degradation, plus monitoring, alerting and cost-per-interaction tracking. Access to the organisers' AWS sandbox, Bedrock and ChatGPT API will be confirmed against their instructions.

**Evaluation (reproducible benchmark)**

The full planned benchmark has 365 text items (core questions in three languages, spelling and colloquial variants, multi-turn dialogues, multi-page, comparison and eligibility, ambiguous, out-of-scope, conflicting/stale/applicability cases, and 40 adversarial and injection cases) plus 60 voice utterances. Because I am an individual participant with a short prototype window, the committed **minimum execution tier** is 116 text items and 30 voice utterances, covering every mandatory category; the full benchmark is the target. Each item has expected source pages, atomic reference facts and an expected action. I will report correctness, citation accuracy, retrieval relevance, completeness, unsupported-claim rate, refusal and escalation accuracy, latency, per-language performance and human evaluation, plus crawl coverage, freshness, concurrency, API reliability and cost per interaction, with confidence intervals; counts in the minimum tier are small, so results are directional. **No results exist yet; none are claimed.**

**Business value (hypotheses to validate in a controlled pilot)**

Faster discovery, more successful searches, consistent and traceable answers, accurate routing to the right channel, and visibility of missing or confusing content. A pilot would baseline the current search, run an opt-in widget with redacted, aggregated analytics and weekly human audits, and decide on pre-agreed gates. No savings or improvement percentages are claimed.

**Feasibility and status**

This is a concept and architecture proposal; nothing has been built or tested. The prototype phase (Dec 10 to 20) targets the five must-have tasks first, with the production-readiness task (Task 6) as a good-to-have; the reranker, voice replies, disaster recovery, a second speech engine and the full benchmark are the first items to defer if time runs short. Individual participant: Doyel Mishra, B.Tech CSE, C.V. Raman Global University, Bhubaneswar. All design, build, evaluation and documentation responsibilities are mine.

---

## Field 3: Theme (dropdown)
**AI Discovery Challenge: AI-Powered Conversational Search Assistant**

## Field 4: Presentation upload
`DOYEL_MISHRA_AU_COMPASS_IDEA.pptx` (editable) or the PDF export. 15 slides (13 core + source-resolution slide + sources slide). Both files are well under 1 MB (limit 50 MB; the form accepts .pptx and .pdf).

## Backup: short description (if a character limit appears)

AU Compass is an evidence-first conversational search assistant for AU Bank's 3,000+ page website. Customers type, speak (voice input in the MVP) or tap suggested questions in English, Hindi or Hinglish. A Python/FastAPI backend retrieves from approved pages using hybrid semantic + keyword search, answers only from that evidence, and cites source pages; a verifier checks every claim and number against its citation, and the assistant abstains or redirects to official channels when evidence is missing. Source rules use product variant, customer cohort, effective dates and bank-approved precedence, so legacy or marked-discontinued documents are labelled rather than discarded or assumed to be invalid and differing variants are not mistaken for conflicts. Crawling is limited to an explicit approved allow-list (a sitemap lists candidates but is not permission; robots.txt is obeyed), refreshed at least every 24 hours and controlled from an admin console. Security: credential/PII blocking, injection defences, no transactions, honest limitations. It embeds via a script snippet or npm widget and has an AWS-compatible path. A reproducible benchmark (365 text + 60 voice planned; committed minimum tier 116 text + 30 voice) will measure quality, safety, latency and cost; no results are claimed yet. Individual entry by Doyel Mishra; all responsibilities are mine.
