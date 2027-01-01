# Weekly LinkedIn BI Card Generator

A local-first weekly workflow for preparing practical BI and analytics Q&A.
Each run creates a LinkedIn-ready PNG preview, a one-page PDF document with a
real clickable profile link, a detailed copy-ready post, and synchronized CSV
and Excel review queues. It never publishes to LinkedIn.

## Design and output

- Natural Crimson colors are read from `website/assets/css/styles.css`; the card canvas
  and surface remain pure white. Content keeps at least 64 px of padding.
- The card has a topic badge, week/date, question, concise answer, optional
  monospace example, key takeaway, and footer profile button. Text wraps and
  scales to fit; generation fails rather than clipping text.
- Pillow produces the PNG. A small standard-library PDF writer embeds that
  image and places a URI link annotation over the visible footer button.
  Standard-library OOXML writes the Excel workbook, so no PDF or spreadsheet
  package needs to be installed.
- Every PNG and PDF is checked against the strict 8,000,000-byte limit.
- `LINKEDIN_PROFILE_URL` is the single generator configuration value in
  `config/__init__.py`. The same value is included in `website/data/manifest.json`
  for website cards and in the post caption.
- The post copy includes a hook, step-by-step explanation, practical BI
  example, takeaway, full profile URL, and 3–5 relevant hashtags.

## Setup

Requires Python 3.10+ and Segoe UI, Arial, or DejaVu Sans. From the repository
root in PowerShell:

```powershell
python -m pip install -r weekly_linkedin_card\requirements.txt
```

Update `LINKEDIN_PROFILE_URL` in
`weekly_linkedin_card\config\__init__.py` only if the profile URL changes. No URL
environment variable is needed.

## Monday review workflow

The default size is `square` (1080 × 1080 px). The other presets are
`portrait` (1080 × 1350 px) and `landscape` (1200 × 627 px). From the repository
root:

```powershell
python -m weekly_linkedin_card --dry-run --size square --update-site
```

Each run creates a matched `.pdf` and `.png` under
`weekly_linkedin_card\archive\<Mon YYYY>\`, plus a `.txt` copy of the full post.
It logs the full caption, hashtags, relative PDF/PNG paths, and review status to:

- `weekly_linkedin_card\queue\linkedin_queue.xlsx`
- `weekly_linkedin_card\queue\linkedin_queue.csv`

Open the queue on Monday, review the newest row, upload its **PDF Path** as a
LinkedIn Document post, and copy **LinkedIn Caption (Copy/Paste)** into the
post. The PDF footer's **Connect on LinkedIn** button is an embedded clickable
link; the PNG is for previews or image posts.

To prepare a portrait edition instead:

```powershell
python -m weekly_linkedin_card --dry-run --size portrait --update-site
```

Landscape is also available with `--size landscape`. Use `--date YYYY-MM-DD`
to set an explicit edition date. Recent questions are not repeated until the
question bank has been exhausted; then generation stops and asks for more
questions.

## Review the files

The generator prints the exact PNG/PDF dimensions and file sizes, and verifies
the embedded profile hyperlink before updating the queue. Open the paired
files for visual review:

```powershell
Get-ChildItem weekly_linkedin_card\archive\*\*.png |
  Sort-Object LastWriteTime -Descending |
  Select-Object -First 1 |
  ForEach-Object { Start-Process $_.FullName }

Get-ChildItem weekly_linkedin_card\archive\*\*.pdf |
  Sort-Object LastWriteTime -Descending |
  Select-Object -First 1 |
  ForEach-Object { Start-Process $_.FullName }

Start-Process weekly_linkedin_card\queue\linkedin_queue.xlsx
```

Run the focused checks from the repository root:

```powershell
python -m unittest discover -s weekly_linkedin_card\tests -v
```

## Website preview

`--update-site` refreshes `website/data/manifest.json` with the edition's PNG and
PDF paths and the configured profile URL. Website cards open the LinkedIn
profile in a new tab with `noopener noreferrer`; the gallery preview itself
uses the PNG. Build and validate the site, then preview the generated output:

```powershell
$site = Join-Path $env:TEMP ("portfolio-site-" + [guid]::NewGuid().ToString("N"))
python website\build.py --output $site
python website\validate.py $site
python -m http.server 8000 --directory $site
```

Open `http://localhost:8000/pages/select-from-experience.html` to review the
**SELECT * FROM Experience** archive.

The Monday GitHub Actions workflow runs at 06:00 UTC and uploads a review
artifact. It cannot persist deduplication state or queue changes to the
repository. Manually sync its archive files, `data/history.json`, queue files,
and website manifest to preserve the next edition's history.

## Optional email review

Email is an explicit, optional human-review delivery method. Configure these
environment variables securely; do not put credentials in source files:

- `CARD_SMTP_HOST`, `CARD_SMTP_USER`, `CARD_SMTP_PASSWORD`
- `CARD_FROM_EMAIL`, `CARD_REVIEW_TO`
- Optional `CARD_SMTP_PORT` (defaults to `587`)

Then run:

```powershell
python -m weekly_linkedin_card --send-review-email --size square --update-site
```

The email includes the PDF, PNG, and detailed caption. It does not post to
LinkedIn. Review the workflow artifact and post manually each Monday.
