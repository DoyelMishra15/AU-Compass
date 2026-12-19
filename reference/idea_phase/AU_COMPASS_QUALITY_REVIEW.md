# AU Compass: quality review (refinement pass)

The reviews below are structured self-reviews by me (Claude) against checklists. They are not independent human reviews. Ask a peer or mentor to read the deck once before you submit.

## 00. Final two corrections (latest change)

| Correction | What changed |
|---|---|
| "Discontinued for incremental sourcing" | Removed the unsupported statement that this marker means a product is closed to new customers. Everywhere it now says the marker alone does not establish whether the terms still apply to existing customers, and bank confirmation is required; the system labels such documents, keeps them, and neither discards them nor assumes either way. The status value "closed to new" became "marked discontinued" (slide 8 chip and step 2, slide 8 case 2, slide 2 card 2 and its title now "legacy and flagged variants", speaker notes for slides 2 and 8, description, traceability T1.8/T1.11 and tests, research register S4, finding 1, resolver row, metadata and case table, jury answer, status table) |
| Graduation | Slide 14 now says "Class of 2027" instead of "graduation expected June 2027". Documents updated to match (no month claimed) |
| Unchanged | 15-slide design, scores (91/100), all other content |

## 0. Individual-participant pass

You confirmed you are participating as an individual. Everything now reflects that and presents all responsibilities as yours.

| Area | Change |
|---|---|
| Slide 14 | Retitled "What gets built, in what order, by one developer" (tag "Delivery plan"). The Team box became "Individual participant": all responsibilities are yours (architecture, backend, crawler and retrieval, speech and widget, admin console, security tests, evaluation, deployment, documentation). "Teammates, if any" wording removed. Plan and cut-lines labelled as your solo order and solo scope |
| Slide notes (all 15) | Same: first-person singular only; slide 14 notes say you cut scope rather than add people |
| First-person voice | Every "we/our" on slides, notes and documents became "I/my" or neutral wording ("the crawler obeys", "AU Compass still requires") |
| Two-person approval | The allow-list approval step assumed a second person. Slide 7 and all documents now say: audit-logged changes, a second bank-side approver in production, and in the prototype you are the only administrator |
| Human evaluation | "2 human raters" and "second person labels 20%" assumed other contributors. Replaced with blind self-rating and re-rating after a delay (intra-rater agreement). An outside volunteer is optional, never assumed. Single-rater and single-speaker limitations are stated |
| Description | "Individual participant: Doyel Mishra ... All responsibilities are mine"; backup description also updated |
| Jury preparation | Opening line says you are participating as an individual; two new Q&As (delivering alone; who reviews your labels); status table row for participation |
| Research register | Personal-detail table: individual participation now marked confirmed |
| Unchanged | Visual design, structure (15 slides), technical content, scores |

Scores are unchanged (91/100): this pass corrects wording and assumptions and does not add technical substance. The single-rater evaluation is now an explicit limitation, which is a candid weakness, not a score change.

## 1. Change log (what changed and why)

| # | Your issue | What changed | Where | Why |
|---|---|---|---|---|
| 1 | Crawler authorisation | Sitemap, robots.txt and authorisation are now three explicit concepts. New gate step in the pipeline: a URL is fetched only if it is on an approved host/path allow-list, no exclusion matches and robots.txt allows. Default deny; signed, versioned allow-list; audit log (production adds a second, bank-side approver); "held for review" queue and counts in the admin console; redirects only to allow-listed hosts. Slide says the prototype crawls only what organisers authorise and that no permission has been granted. | Deck slides 7, 9, 11 and notes; description; traceability T1.0, T1.1, T1.3, T1.5; research §7 | The brief says to use only authorised content; a sitemap lists candidates and robots.txt is a directive, so neither is permission |
| 2 | Source authority and applicability | New slide 8. Metadata: source type, variant, cohort, effective/expiry, supersession, status, bank-approved precedence. Five-step resolution (scope, applicability, dates, precedence, conflict test). Four labelled cases show that variant differences are not conflicts and that a "discontinued for incremental sourcing" marker is kept and labelled, not discarded, with no assumption about existing customers (corrected further in section 00). Slide 2 and the evidence gate were reworded to match. The precedence table is stated as a proposal needing bank approval. | Slides 2, 6, 8; description; traceability T1.8, T1.11; research §8 | My earlier wording ("stale content is real") could be read as treating legacy documents as invalid |
| 3 | Speech engine | Sarvam reference updated to Saaras v4 as the current documented model; Saarika v2.5 marked deprecated and not used. Independent benchmarking retained; slides and docs say vendor documentation is not my result. I re-checked Sarvam's docs; the model/version wording differs between some pages, so the register says to confirm at integration. | Slide 10, 15; description; research S10; jury prep | Accuracy and currency |
| 4 | Competitor comparison | Slide 5 rebuilt: columns are "typical" approaches with hedged wording ("varies", "depends on setup") instead of ●/○ symbols; no claims about all LLMs, FAQs or commercial search; explicit statement that no product was tested; auro limited to what its public page says; AU Compass column labelled design intent | Slide 5; research §5 | Defensibility |
| 5 | Personal details | Individual-entry claim was removed in that pass because it was unconfirmed; you have since confirmed it (section 0). "Deployed on Render" and "multilingual RAG prototype" removed. CareerLens kept only as "a resume-analysis app", flagged as context. Graduation (now shown as "Class of 2027") and university kept because they come from your saved profile, flagged for your confirmation. Table of every claim checked in the research register. | Slide 14; description; jury prep; research §5a | You asked for nothing unconfirmed |
| 6 | Clickable references | 17 working hyperlinks on a new, readable sources slide (12 pt): NSE filing, AU fee pages and example PDFs, AWS docs, Sarvam docs, RBI report. Same 17 links survive in the PDF. | Slide 15 | Readability and verifiability |
| 7 | Feasibility | Benchmark now has three tiers. Full plan (365 text, 60 voice) stays as the target. Committed minimum execution tier: 116 text and 30 voice, covering every mandatory category, estimated 12–15 hours (planning estimate, not measured). Stretch ~240/45. Slide 12 chart shows both. Small-n caveats added; load test 10/50 users in the minimum tier. Slide 14 adds an estimated day-by-day order and cut-lines. | Slides 12, 14; description; traceability §C; jury prep | A one-person 11-day window cannot safely promise the full set |
| 8 | Visual quality | Architecture: chips enlarged to 12 pt, operations chips rearranged into a 2×3 grid, code snippet to 12 pt. Sources moved from a cramped 10 pt list to their own slide at 12 pt. Slide 5 symbol-size issue removed with the table redesign. | Slides 9, 15 | Legibility |

Also changed (not requested): the jury preparation document was updated so it no longer says "individual entry" or names old slide numbers, and it gained two answers (crawl permission; benchmark feasibility).

**Structure:** the deck grew from 13 to 15 slides (new slide 8 on source resolution; new slide 15 for sources). The visual identity and the order of the other slides are unchanged. If you prefer 14 slides, slide 15 can be moved to an appendix without losing content, since the sources are also in the research register.

## 2. Review round 3 (on the refined package)

**Business executive:** the authorisation and applicability model addresses the main trust risk (wrong or inapplicable answers; unauthorised crawling). Open: the bank, not me, decides precedence and whether terms of a document marked "discontinued for incremental sourcing" apply to existing customers.

**Architect:** the gate, resolver and tiers are coherent and testable. Open risks: metadata extraction from PDFs and URL paths will be imperfect (mitigated by "unknown" status and admin overrides); JS-rendered pages unverified; Devanagari BM25 tokenisation; Hinglish speech quality unmeasured; sandbox model availability unconfirmed.

**Critical jury:** differentiation is now stated more modestly and defensibly. Weakest points: nothing is built; solo scope is ambitious even with cut-lines; applicability is only as good as extracted metadata.

## 3. Rubric (my own weights, not AU Bank's)

| Category | Weight | Previous | Now | Explanation |
|---|---:|---:|---:|---|
| Banking problem and relevance | 15 | 14 | 14 | Public-site evidence is stronger and more careful, but there is still no customer data |
| Innovation and differentiation | 15 | 12.5 | 13 | The applicability-aware resolver adds substance; still engineering rigour rather than novel research, and competitors are not tested |
| Functional solution and user journeys | 15 | 14 | 14 | Journeys remain designed, not demonstrated |
| Technical architecture and feasibility | 15 | 13 | 13.5 | Authorisation gate and benchmark tiers make the plan more honest; still one person, 11 days, unverified sandbox |
| Security and responsible AI | 15 | 13.5 | 14 | Permission-controlled crawling and approval workflow add governance; nothing is tested, filters are probabilistic |
| Business value and evaluation | 10 | 8 | 8.5 | Feasible benchmark tier; still zero measured results and hypothetical value |
| Completeness against official requirements | 10 | 9.5 | 9.5 | All requirements mapped; Task 6 items partly production-only |
| Presentation and communication | 5 | 4.5 | 4.5 | Cleaner references and architecture; 15 slides, several dense, some text 11–12 pt, chart labels 9–10 pt |
| **Total** | **100** | **89** | **91** | |

**91/100, below 95.** I have not inflated it. The remaining gap needs things I cannot produce at idea stage: measured results and tested guardrails (about 4 points), a real human review, confirmed organiser permissions and sandbox resources, and bank confirmation of precedence and applicability rules.

## 4. Remaining limitations

1. No code, crawl, benchmark result, deployment or speech test exists. All performance and quality statements are plans.
2. No crawl permission has been granted. The prototype scope depends on the organisers' authorisation.
3. Whether a document marked "discontinued for incremental sourcing" still applies to existing customers is unknown; the marker alone does not establish it and the bank must confirm. The default precedence order is only my proposal.
4. Metadata extraction (variant, cohort, dates, status) from PDFs and URLs will be imperfect.
5. Hinglish speech and retrieval quality are unmeasured. Vendor documentation (Amazon, Sarvam) is not my result.
6. The minimum benchmark tier has small per-category counts. Labelling-time estimates are unmeasured planning estimates. A second rater may not be available.
7. Whether site pages need client-side rendering, how many sitemap URLs exist, and whether Hindi pages exist are unverified.
8. Your saved-profile facts (university, Class of 2027) and the CareerLens mention should still be confirmed by you.
9. The PPTX was validated and rendered with LibreOffice; I could not open it in PowerPoint. Hindi text and fonts are the most likely place to differ.

## 5. QA record for this pass

| Check | Result | Method |
|---|---|---|
| All 15 slides rendered and inspected | Pass | Rendered to PDF; changed slides inspected, then re-inspected after fixes |
| Overflow/overlap | Pass after fixes | Fixed slide 5 box overlap, slide 8 and 14 font sizes, slide 10 footnote wrap |
| Hyperlinks | Pass | 17 hyperlinks in the PPTX and 17 link annotations in the PDF |
| Speaker notes | Pass | 15 slides, 15 notes (about 8 minutes of talking points; the 3-minute script is in the jury document) |
| Unfilled placeholders | Pass | Scan: none; deliberate mock-up brackets only |
| Unconfirmed personal claims | Pass | Scan for "individual", "Render", "RAG prototype": none in the deck; "Saarika" appears only in the deprecation notes |
| Deck/description/traceability consistent | Pass | Same tiers (365/60 full, 116/30 minimum), slide references updated, same Saaras v4 wording |
| File sizes | Pass | PPTX about 157 KB, PDF about 411 KB (limit 50 MB) |
| UC1 must-haves preserved | Pass | Traceability T1–T5 intact; T1.0 and T1.11 added |
