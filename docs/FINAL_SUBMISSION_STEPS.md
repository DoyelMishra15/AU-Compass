# Final AUreka Phase 4 submission steps

The local delivery package is complete, but two account-side actions remain: public GitHub publication and the HackerEarth form submission.

## 1. Publish the source code

From the extracted `AU_COMPASS_MVP` directory, first review `.gitignore` and confirm that no `.env` or private key has been added. The supplied ignore rules exclude `.env`, virtual environments, local databases, caches and `node_modules`.

If GitHub CLI is installed and you are signed in (`gh auth login`):

```bash
git init -b main
git add .
git status --short
git commit -m "Submit AU Compass Phase 4 prototype"
gh repo create au-compass --public --source=. --remote=origin --push
```

If the repository already exists, create it as public on GitHub, then use its HTTPS URL:

```bash
git init -b main
git add .
git status --short
git commit -m "Submit AU Compass Phase 4 prototype"
git remote add origin https://github.com/<YOUR_USERNAME>/au-compass.git
git push -u origin main
```

Replace `<YOUR_USERNAME>` with the account that owns the submission. Open the repository in a signed-out/private browser window to confirm that it is publicly readable. Do not commit `.env`, tokens, AWS credentials, customer data or local database files.

## 2. Upload on HackerEarth

Use the event's final submission form and provide:

- **Source Code:** the public GitHub repository URL after confirming public access.
- **Solution Presentation:** `AU_COMPASS_PHASE4_SOLUTION.pptx` (the PDF is a viewing copy; PowerPoint is the mandatory presentation format).
- **Live Demo:** leave blank / mark unavailable unless a separately authorised deployment is created. This package has no public deployment.

Review the status/confirmation after submission and keep a copy of the confirmation page or email.

## 3. Keep claims aligned with the prototype

The code and deck clearly state that AU Bank data has not been crawled, the allow-list is empty, the AWS environment was not used, PostgreSQL/pgvector was not verified here, browser end-to-end testing was blocked, and voice accuracy has not been measured. Do not remove these qualifications or present synthetic example amounts as bank fees.
