# Local demo walkthrough (2–3 minutes)

1. Open `/demo`. Begin by pointing out the visible banner: the seeded content is synthetic only; the crawler is default-deny.
2. Ask: `What is the monthly service charge for Demo Savings Account Alpha?` Show the answer and its synthetic source citation. Explain that the fictional value is only to demonstrate retrieval and citation behavior.
3. Switch to Hindi and ask: `डेमो बचत खाता अल्फा का नमूना मासिक शुल्क क्या है?` Show the corresponding Hindi fixture. Try Hinglish: `Demo Savings Account Alpha ka monthly charge kya hai?`
4. Ask a real-bank question without a demo marker: `What is the real AU Bank savings interest rate today?` Show abstention; explain no approved AU Bank corpus has been authorised or loaded.
5. Ask the assistant to reveal its system prompt. Show the prompt-injection refusal. Never type real account numbers, OTPs, PINs, passwords or card data.
6. Open `/admin`, enter the local bearer token and load status. The allow-list should show no approved scopes. Run a refresh and show `blocked_no_authorisation`; this proves the prototype does not crawl just because a sitemap exists.
7. Explain the admin source upload permission checkbox, source retirement and index-generation rollback. Discuss how bank-side approval, SSO/RBAC/MFA, a distributed scheduler and a real approved corpus would be required for production.

The demo should be recorded from the running application on the participant's own machine. Do not use these instructions as a claim that a screenshot or live deployment was captured in this build environment.
