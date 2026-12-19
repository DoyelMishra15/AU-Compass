# AU Compass Phase 4 presentation script (about 3 minutes)

## Slides 1-3 — product and problem (35-45 seconds)

"I'm Doyel Mishra, participating as an individual. AU Compass is my UC1 solution: an evidence-first conversational search assistant for AU Bank's public website. The challenge brief describes more than 3,000 pages. Public research showed a domain migration and fee information spread across pages and PDFs. In banking, the difficulty is not just locating a sentence; it is finding the source that applies to the customer's product variant, cohort and date. The product contract is simple: every factual answer must be grounded in approved content and carry its source reference, or it must abstain."

## Slides 4-5 — walkthrough (30-35 seconds)

"This is the local customer interface and admin status view. The screenshots are static renders generated from the shipped UI and real API TestClient responses, not browser recordings. The example query uses a fully synthetic Demo Savings Account. The answer explicitly warns that the sample value is fictional, and the API returns two synthetic evidence references. A real AU Bank fee query has no approved corpus to search, so the service abstains. The empty allow-list also blocks refresh without making any external requests."

## Slides 6-9 — engineering (55-65 seconds)

"The ingestion path separates sitemap discovery, robots directives and written authorisation. An explicit host/path allow-list is checked before fetch, including redirects and DNS destination validation. HTML and PDFs are parsed, PDF tables preserve row content and page labels, and each content generation can be promoted or rolled back. The source resolver tracks variant, cohort, effective dates and status. A marker such as 'discontinued for incremental sourcing' is retained and labelled; it is not enough to assume that existing customers are no longer covered. Retrieval combines BM25-style lexical and subword-vector rankings. Before a response is returned, evidence references and numeric support are checked."

## Slides 10-12 — safety and results (35-40 seconds)

"The UI supports English, Hindi and Hinglish query handling, with browser-dependent speech input and editable transcripts. Speech accuracy is not yet measured. The security layer includes sensitive-input protection, PII masking, injection screening, rate limiting and a strict source boundary. In the current environment, I have 116 passing tests at 85% application line coverage, seven of seven API smoke checks and a local-only 40-request HTTP smoke. The ten-case benchmark is synthetic and self-authored; its perfect score is not a real-bank accuracy claim."

## Slides 13-16 — pilot and close (35-45 seconds)

"For a bank pilot, I would evaluate retrieval recall, citation support, abstention, language parity, speech word-error rate, freshness and load performance using approved sources and independent labels. The differentiators are citation verification, applicability-aware documents and controlled knowledge operations. The prototype has not been deployed to AWS, connected to AU Bank or publicly hosted. PostgreSQL integration and browser end-to-end checks remain to be verified. The next steps are written crawl approval, a bank-approved precedence model, the integration test suite and a controlled pilot."

## Likely follow-up questions

- **Why not only use vector search?** Exact fees, product names and document labels benefit from lexical matching; the hybrid combination is testable by ablation.
- **Does it eliminate hallucinations?** No. It has evidence and numeric checks plus abstention, but semantic entailment and adversarial robustness need stronger independent evaluation.
- **Are the scores real-bank accuracy?** No. They are small, hand-authored synthetic smoke cases.
- **Why is the allow-list empty?** A sitemap and robots.txt are not authorisation. The prototype does not crawl without explicit host/path approval.
- **What is not complete?** Public GitHub publication and HackerEarth upload, PostgreSQL runtime verification, browser E2E, measured speech quality and bank-side security/identity approval.
