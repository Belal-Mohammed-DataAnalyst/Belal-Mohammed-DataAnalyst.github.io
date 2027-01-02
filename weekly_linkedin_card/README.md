# Weekly LinkedIn BI Card Generator

A local-first weekly workflow for preparing practical BI and analytics Q&A.
Each run creates a LinkedIn-ready PNG preview, a one-page PDF document with
clickable LinkedIn-profile and portfolio links, a detailed copy-ready post,
and synchronized CSV and Excel review queues. It never publishes to LinkedIn.

## Design and output

- Natural Crimson colors are read from `website/assets/css/styles.css`: `#d94644`
  primary, `#fdecec` blush, and a pure `#ffffff` canvas, with no dark mode.
- The layout order is topic badge and `Week XX • MMM YYYY`, question with a
  crimson left bar, `ANSWER`, topic-specific definition heading and body,
  inline `KEY TAKEAWAY:`, then the author and two link pills. The semantic-layer
  copy matches the Week 04 reference. Text wraps and scales to fit; generation
  fails rather than clipping text.
- Pillow produces the PNG. A small standard-library PDF writer embeds that
  image and places a URI link annotation over the visible footer button.
  Standard-library OOXML writes the Excel workbook, so no PDF or spreadsheet
  package needs to be installed.
- Every PNG and PDF is checked against the strict 8,000,000-byte limit.
- The footer reads `Belal Mohammed · Senior BI Developer & Data Analyst` and
  displays clickable **Connect on LinkedIn →** and **Visit Website →** links.
  `LINKEDIN_PROFILE_URL` and `WEBSITE_URL` are configured in
  `config/__init__.py`. The manifest records both links and the card author.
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

The card series is **SELECT * FROM Experience**. The default size is
`square` (1080 × 1080 px/pt, 1:1). The other presets are
`portrait` (1080 × 1350 px) and `landscape` (1200 × 627 px). From the repository
root:

```powershell
python -B -m weekly_linkedin_card --dry-run --size square --update-site
```

Each run creates a matched `.pdf` and `.png` under
`weekly_linkedin_card\archive\<Mon YYYY>\`, plus a `.txt` copy of the full post.
It logs the full caption, hashtags, relative PDF/PNG paths, and review status to:

- `weekly_linkedin_card\queue\linkedin_queue.xlsx`
- `weekly_linkedin_card\queue\linkedin_queue.csv`

The queue's required columns are `Topic`, `Week_Label`, `Question`, `Answer`,
`Key_Definition_Heading`, `Key_Definition`, `Key_Takeaway`, `LinkedIn_URL`,
`Website_URL`, `PDF_Path`, and `PNG_Path`; caption, hashtags, and status columns
remain for review. Open the queue on Monday, upload **PDF_Path** as a LinkedIn
Document post, and copy **LinkedIn Caption (Copy/Paste)** into the post. Both
visible PDF footer pills have clickable URI annotations. PDF page dimensions
match the PNG's pixel dimensions in points, and both file types must remain
under 8 MB.

To re-render a known date/question without consuming the next unused question:

```powershell
python -B -m weekly_linkedin_card --dry-run --date 2027-01-25 --size square --question-id semantic-layer
```

`--dry-run` still writes the local archive, queue, and history files, but sends
no email and does not post to LinkedIn. It does not update the website manifest
unless `--update-site` is explicitly passed.

To prepare a portrait edition instead:

```powershell
python -B -m weekly_linkedin_card --dry-run --size portrait --update-site
```

Landscape is also available with `--size landscape`. Use `--date YYYY-MM-DD`
to set an explicit edition date. Recent questions are not repeated until the
question bank has been exhausted; then generation stops and asks for more
questions.

## Review the files

The generator prints the exact PNG/PDF dimensions and file sizes, and verifies
both embedded footer hyperlinks before updating the queue. Open the paired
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
python -B -m unittest discover -s weekly_linkedin_card\tests -v
```

## Website preview

`--update-site` refreshes `website/data/manifest.json` with the edition's PNG and
PDF paths and the configured profile URL. Website cards open the LinkedIn
profile in a new tab with `noopener noreferrer`; the gallery preview itself
uses the PNG. Build and validate the site, then preview the generated output:

```powershell
$site = Join-Path $env:TEMP ("portfolio-site-" + [guid]::NewGuid().ToString("N"))
python -B website\build.py --output $site
python -B website\validate.py $site
python -m http.server 8000 --directory $site
```

Open `http://localhost:8000/blog-contact.html` to review the **My Blog** archive;
the standalone contact form is at `http://localhost:8000/contact.html`.

The read-only `monday-review.yml` workflow runs at 06:00 UTC and uploads a
review artifact; it does not persist deduplication state. The
`weekly-linkedin-card.yml` workflow runs at 07:00 UTC (09:00 EET in Cairo
winter, 10:00 EEST in summer), generates the Monday edition, and commits only
the card archive, queue/history, and website manifest. It skips dates already
recorded in history and skips commits without archive or queue changes. Manual
runs must target `main`; an optional edition date must be a Monday. GitHub may
disable scheduled workflows in public repositories after 60 days without
repository activity; see the root README for the re-enable note.

## Optional email review

Email is an explicit, optional human-review delivery method. Configure these
environment variables securely; do not put credentials in source files:

- `CARD_SMTP_HOST`, `CARD_SMTP_USER`, `CARD_SMTP_PASSWORD`
- `CARD_FROM_EMAIL`, `CARD_REVIEW_TO`
- Optional `CARD_SMTP_PORT` (defaults to `587`)

Then run:

```powershell
python -B -m weekly_linkedin_card --send-review-email --size square --update-site
```

The email includes the PDF, PNG, and detailed caption. It does not post to
LinkedIn. Review the workflow artifact and post manually each Monday.
