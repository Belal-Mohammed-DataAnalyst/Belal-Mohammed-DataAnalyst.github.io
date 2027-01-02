# Belal Mohamed | BI Developer and Data Analyst

Portfolio website and local-first weekly LinkedIn card workflow for practical BI
and analytics Q&A. LinkedIn posts are reviewed and published manually.

[Portfolio](https://belal-mohammed-dataanalyst.github.io/) ·
[LinkedIn](https://www.linkedin.com/in/belal-mohamed-ali/) ·
[CV (PDF)](website/assets/documents/Belal_Mohamed_CV.pdf) ·
[GitHub](https://github.com/Belal-Mohammed-DataAnalyst) ·
[Email](mailto:mr.belalmohamed.ali@gmail.com)

## Repository map

- `website/` — static five-page portfolio, shared Natural Crimson CSS/JS,
  project sources, sitemap, and the My Blog card manifest.
- `weekly_linkedin_card/` — Python card generator, question bank, dedupe history,
  month-based PDF/PNG archive, and synchronized CSV/XLSX review queue.
- `.github/workflows/` — pull-request validation, GitHub Pages deployment,
  Monday card generation, and review-artifact workflows.
- `.github/governance/` — repository AI instructions, goal, session log, and
  lessons.

The site and card renderer share the Natural Crimson CSS tokens. The website
build copies each manifest-referenced card into the publishable site, preserving
the archive folder structure. Pillow is used instead of a browser renderer for
predictable card typography and linked PDF output without requiring Chromium.

## Website pages — exactly five

| Navigation label | Route in built site |
| --- | --- |
| Home | `/` |
| Experience | `/skills-experience.html` |
| Projects | `/projects-services.html` |
| My Blog | `/blog-contact.html` |
| Contact Me | `/contact.html` |

All pages share a responsive navigation and footer. The build validator rejects
any artifact that does not contain exactly these five HTML routes.

## Build and preview

From the repository root in PowerShell:

```powershell
$site = Join-Path $env:TEMP ("portfolio-site-" + [guid]::NewGuid().ToString("N"))
python -B website\build.py --output $site
python -B website\validate.py $site
python -m http.server 8000 --directory $site
```

Preview all five routes:
`http://localhost:8000/`,
`http://localhost:8000/skills-experience.html`,
`http://localhost:8000/projects-services.html`,
`http://localhost:8000/blog-contact.html`, and
`http://localhost:8000/contact.html`. The root must render Home
directly, with no redirect or automatic fragment jump. The build uses only
the standard library and the shared generator configuration. It fails on
missing manifest assets, unresolved template values, missing `.nojekyll`, or
extra/missing page routes.

## GitHub Pages source

The deploy workflow builds the static site from `website/` (and packages the
manifest-referenced weekly cards) and deploys its artifact with GitHub Pages
Actions. In repository settings, set **Settings → Pages → Build and deployment
→ Source → GitHub Actions**. The repository root contains this README rather
than the site's `index.html`; publishing the root as a branch-based Pages
source makes GitHub Pages render the README instead of the portfolio.

## Repository guardrail — keep the verified site at five pages

- **Never add a sixth page.** Keep exactly the five routes listed above; do not
  add sub-pages, redirects, or generated routes.
- After the five-page site passes local preview and is merged, freeze page
  templates, navigation, layout, and routes from automation. Any website
  presentation or route change requires a separate manual PR with the
  `website-change-approved` label; `.github/workflows/validate.yml` enforces
  this for `website/` changes other than the card manifest. Configure the
  workflow's `validate` check as required in branch protection so a failed
  approval gate blocks merging.
- Scheduled card automation may write only within `weekly_linkedin_card/` and
  `website/data/manifest.json`; it must not edit site pages or routes. After
  every website update, build/validate and preview all five routes locally
  before merge.

## Monday LinkedIn review

Install the pinned generator dependency and run the tests:

```powershell
python -m pip install -r weekly_linkedin_card\requirements.txt
python -B -m unittest discover -s weekly_linkedin_card\tests -v
python -B -m weekly_linkedin_card --dry-run --size square --update-site
```

Open `weekly_linkedin_card\queue\linkedin_queue.xlsx` on Monday. Review the
newest row, upload its PDF as a LinkedIn Document post, and copy the
`LinkedIn Caption (Copy/Paste)` cell. The PDF footer contains real profile and
website hyperlinks; the matching PNG is used for previews. The card series is
**SELECT * FROM Experience**, displayed on the My Blog page. Editions are
stored under `weekly_linkedin_card\archive\<Mon YYYY>\`.

`weekly-linkedin-card.yml` generates the square card every Monday at 07:00 UTC
(09:00 EET in Cairo during winter, 10:00 EEST during daylight saving time) and
commits only `weekly_linkedin_card/` outputs plus `website/data/manifest.json`.
It rejects changes outside that allowlist, skips an edition already recorded
for the Monday, and skips commits when no archive or queue changes were made.
Use **Actions → Generate weekly LinkedIn card → Run workflow** on `main` for a
manual test; an optional edition date must be a Monday.
The repository/organization must permit `GITHUB_TOKEN` content writes and allow
the workflow to push to `main`; it does not bypass branch protection.

GitHub automatically disables scheduled workflows in public repositories after
60 days without repository activity. If this repository is inactive that long,
re-enable the workflow from the Actions tab. The separate `monday-review.yml`
workflow remains read-only: it uploads a review artifact at 06:00 UTC and does
not write to the repository or publish to LinkedIn. Changes merged into `main`
are deployed through GitHub Pages Actions; configure repository Pages to use
**GitHub Actions** once.

## Project work

- [Flight delay analysis](website/projects/power-bi/flight-delay-analysis/README.md)
  — Power Query, DAX, and SQL on a 2,000-row historical sample; the dashboard
  is not yet built or validated.
- [Superstore profit analysis](website/projects/power-bi/superstore-profit-analysis/README.md)
  — sample sales model with Power Query, DAX, and SQL; dashboard pending.
- [Bikeshare usage analysis](website/projects/python/bikeshare-analysis/README.md)
  — reproducible Python analysis with tests, aggregate outputs, and charts.
- [Medical appointment no-show analysis](website/projects/python/appointment-noshow/README.md)
  — Python analysis; observed associations are not causal findings.

Power BI `.pbix` files, dashboard screenshots, and live report links are not
available. Verify portfolio impact claims against their source, scope, and
period before reuse. The contact form uses its existing Formspree endpoint.
