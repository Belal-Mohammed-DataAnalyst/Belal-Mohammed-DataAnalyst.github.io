# AI Goal and Plan

## Single goal

Make this the best freelance portfolio website for Belal Mohamed as a Power BI Developer, BI Developer, and Data Analyst. Help recruiters and freelance clients quickly understand his expertise, trust the evidence, and contact him.

## Current status

- The concise homepage links to dedicated About, Services, Projects, Skills, Experience, Contact, and `SELECT * FROM Experience` pages under `website/`.
- The site includes shared responsive navigation/footer, keyboard focus states, a skip link, reduced-motion support, SEO metadata, Open Graph metadata, and structured data.
- Four project cards are filterable by tool. Two Python projects include reproducible code, tests, aggregate outputs, and charts. Two Power BI projects include SQL, Power Query, and DAX source assets under `website/projects/`.
- `website/build.py` creates the GitHub Pages package and includes manifest-referenced card files. Pull requests validate the site and generator; `main` deploys with GitHub Pages Actions. The Monday workflow only uploads a review artifact and does not persist state to the repository.
- There are no validated Power BI `.pbix` files, dashboard screenshots, or live report links. Do not imply otherwise.
- The user-site root is `https://belal-mohammed-dataanalyst.github.io/`. The former `/Belal_Mohamed.github.io/` path returns 404; the live root currently serves an older version. Local changes are not published; after merging, set repository Pages source to GitHub Actions.
- Impact figures, education dates, credentials, and project names differ between the website and available CV versions. Confirm the authoritative details before changing factual claims.
- Testimonials and independently attributable client results are not currently available.

## Prioritized roadmap

### Phase 1 — Positioning and conversion

- Keep the first screen explicit about Power BI Developer / BI Developer / Data Analyst expertise and freelance availability.
- Make the PDF CV, project navigation, and contact action easy to find.
- Align project claims, education dates, credentials, and outcome figures with confirmed evidence.
- Verify the contact form and all profile, email, CV, and project links before publication.

### Phase 2 — Project proof

- Build and validate the two Power BI reports in Power BI Desktop; add real dashboard screenshots and live report links only when available and approved.
- Expand each case study around the business question, data and limitations, modeling/ETL, DAX or SQL, findings, and recommendations.
- Keep Python, SQL, Power Query, and ETL examples reproducible, with setup steps and tests.
- Add measurable impact only when Belal can substantiate the result, scope, and time period. Never fabricate clients, testimonials, metrics, or certifications.

### Phase 3 — Trust and optimization

- Add genuine testimonials or client outcomes only with permission and attribution.
- Create a purpose-made Open Graph image when Belal supplies or approves one.
- Review mobile usability, accessibility, page weight, link health, and search metadata after content changes.
- Add privacy-respecting analytics only if Belal chooses a provider and supplies the required privacy information.

## Never change without explicit direction

- The personal brand/name `Belal Mohamed` and intended positioning as a Power BI / BI Developer and Data Analyst.
- Contact details: `mr.belalmohamed.ali@gmail.com`, `+20 115 116 3177`, LinkedIn `https://www.linkedin.com/in/belal-mohamed-ali/`, and GitHub `https://github.com/Belal-Mohammed-DataAnalyst`.
- The site URL `https://belal-mohammed-dataanalyst.github.io/`, existing working link destinations, and configured Formspree form ID `xrpkdrow`.
- Existing experience, credentials, education, and impact claims. Do not silently rewrite or strengthen factual claims; flag uncertainties for Belal to confirm.

## Validation checklist

### Before editing

- Read `AI_MISTAKES_AND_LESSONS.md`, `AI_INSTRUCTIONS.md`, the latest `AI_SESSION_LOG.md` entry, and this file.
- Confirm the active repository and worktree; inspect the target files and check existing links before changing them.
- Limit changes to the active site and files necessary for the task. Show a diff before removing or overwriting existing content.
- Do not invent facts, clients, testimonials, results, credentials, screenshots, or live report URLs.
- Never stage, commit, push, publish, deploy, create branches or pull requests, or rewrite Git history.

### Before finishing

- Check HTML structure, local links/assets, navigation, responsive/accessibility behavior, and JavaScript syntax.
- Run focused existing Python tests when project code or data changes; do not install dependencies without approval.
- Review the final diff and ensure no unrelated or sensitive files changed.
- Append a truthful session summary to `AI_SESSION_LOG.md` and mistakes/failed commands/wrong assumptions to `AI_MISTAKES_AND_LESSONS.md`.
- Report changed files, validation results, unresolved information needed from Belal, and that changes remain local and unstaged.