# Belal Mohamed | BI Developer and Data Analyst

Portfolio website and local-first weekly LinkedIn card workflow for practical BI
and analytics Q&A. LinkedIn posts are reviewed and published manually.

[Portfolio](https://belal-mohammed-dataanalyst.github.io/) ·
[LinkedIn](https://www.linkedin.com/in/belal-mohamed-ali/) ·
[CV (PDF)](website/assets/documents/Belal_Mohamed_CV.pdf) ·
[GitHub](https://github.com/Belal-Mohammed-DataAnalyst) ·
[Email](mailto:mr.belalmohamed.ali@gmail.com)

## Repository map

- `website/` — static multi-page portfolio, shared Natural Crimson CSS/JS,
  project sources, sitemap, and the `SELECT * FROM Experience` manifest.
- `weekly_linkedin_card/` — Python card generator, question bank, dedupe history,
  month-based PDF/PNG archive, and synchronized CSV/XLSX review queue.
- `.github/workflows/` — pull-request validation, GitHub Pages deployment, and
  Monday review-artifact workflows.
- `.github/governance/` — repository AI instructions, goal, session log, and
  lessons.

The site and card renderer share the Natural Crimson CSS tokens. The website
build copies each manifest-referenced card into the publishable site, preserving
the archive folder structure. Pillow is used instead of a browser renderer for
predictable card typography and linked PDF output without requiring Chromium.

## Website pages

| Page | Route in built site |
| --- | --- |
| Home | `/` |
| About | `/pages/about.html` |
| Services | `/pages/services.html` |
| Projects | `/pages/projects.html` |
| Skills | `/pages/skills.html` |
| Experience | `/pages/experience.html` |
| SELECT * FROM Experience | `/pages/select-from-experience.html` |
| Contact | `/pages/contact.html` |

The old weekly-series page is retained as a redirect to the new series route.
All pages share a responsive navigation and footer.

## Build and preview

From the repository root in PowerShell:

```powershell
$site = Join-Path $env:TEMP ("portfolio-site-" + [guid]::NewGuid().ToString("N"))
python website\build.py --output $site
python website\validate.py $site
python -m http.server 8000 --directory $site
```

Preview `http://localhost:8000/` and
`http://localhost:8000/pages/select-from-experience.html`. The build uses only
the standard library and the shared generator configuration. It fails on
missing manifest assets or unresolved template values.

## Monday LinkedIn review

Install the pinned generator dependency and run the tests:

```powershell
python -m pip install -r weekly_linkedin_card\requirements.txt
python -m unittest discover -s weekly_linkedin_card\tests -v
python -m weekly_linkedin_card --dry-run --size square --update-site
```

Open `weekly_linkedin_card\queue\linkedin_queue.xlsx` on Monday. Review the
newest row, upload its PDF as a LinkedIn Document post, and copy the
`LinkedIn Caption (Copy/Paste)` cell. The PDF footer contains a real profile
hyperlink; the matching PNG is used for previews. Editions are stored under
`weekly_linkedin_card\archive\<Mon YYYY>\`.

The Monday GitHub Actions job is read-only: it uploads the generated edition,
archive, queue, history, manifest, and validated site preview as an artifact.
Download and manually sync the archive, queue, history, and manifest if you
want deduplication to persist in the repository. It does not publish to
LinkedIn or write to the repository. Changes merged into `main` are deployed
through GitHub Pages Actions; configure repository Pages to use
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
