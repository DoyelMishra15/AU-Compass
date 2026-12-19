# Security and privacy controls

## Implemented in this local MVP

- Default-deny host/path allow-list. The supplied allow-list contains no approved host.
- Exclusion path patterns override allow-list inclusion.
- robots.txt must be successfully retrieved and permits each page fetch; failure is fail-closed.
- Content URLs and crawler metadata endpoints must use HTTPS; non-standard ports and user-info credentials in URLs are rejected.
- URL paths are repeatedly decoded and rejected if they contain encoded separators, traversal segments, backslashes, null bytes or malformed percent-encoding.
- The live crawler resolves approved hostnames before requests and blocks private, loopback, link-local and reserved IP destinations; DNS failures fail closed. This pre-request check is enabled for the app-owned HTTP client, but the HTTP transport resolves the hostname separately; production also requires network egress controls or IP-pinned transport to close DNS-rebinding/TOCTOU risk.
- Redirects are followed manually and every target is re-checked against the allow-list; off-scope redirect targets are blocked.
- robots.txt and sitemap XML are fetched only from an already approved host; content pages still require their own exact host/path allow-list match.
- Crawl page count, response-byte size and request delay are bounded by configuration.
- Request length and thread-safe, bounded per-IP chat rate limits (per process).
- Prompt-injection pattern screening before retrieval.
- Deterministic blocks for credential/account/card-number, PAN and UPI-ID patterns; flagged queries are not written to conversation history.
- Email/phone and sensitive-pattern masking before ordinary chat history storage.
- Admin routes require a bearer token; token is read from environment configuration, not source code.
- Admin refresh, rollback and upload actions are audit logged.
- General-information-only boundary; no transactions or account access.
- Citation and numeric checks; abstention when no acceptable evidence is available.

## Explicit limitations

The prompt-injection detector is rule-based and not a guarantee against novel attacks. The PII patterns are defensive heuristics, not a complete DLP product. The in-memory rate limiter is per process and does not coordinate across replicas. Local admin auth is one shared token, not bank RBAC/MFA. Logs should not be considered a bank audit system. The prototype has not undergone penetration testing or an independent privacy review.

## Do not use with

Real customer or personal financial data, credentials, account identifiers, card data, PINs, passwords, OTPs or CVVs. The AUreka AWS manual requires synthetic or public data only and prohibits real customer/bank/PII uploads to the sandbox.

## Production controls still required

Bank-approved identity federation and RBAC/MFA; per-user/role audit; managed secret storage (AWS Systems Manager Parameter Store SecureString or Secrets Manager); signed/versioned configuration; two-person bank approval for allow-list changes; approved audio-processing path; retention and deletion rules; WAF/abuse controls; threat modelling, penetration testing and legal/compliance review.
