import re
from pathlib import Path


PACKAGE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = PACKAGE_DIR.parent
WEBSITE_DIR = REPO_ROOT / "website"
STYLESHEET = WEBSITE_DIR / "assets" / "css" / "styles.css"
ARCHIVE_DIR = PACKAGE_DIR / "archive"
DATA_DIR = PACKAGE_DIR / "data"
HISTORY_FILE = DATA_DIR / "history.json"
SITE_MANIFEST = WEBSITE_DIR / "data" / "manifest.json"
QUEUE_DIR = PACKAGE_DIR / "queue"
QUEUE_CSV = QUEUE_DIR / "linkedin_queue.csv"
QUEUE_XLSX = QUEUE_DIR / "linkedin_queue.xlsx"

LINKEDIN_PROFILE_URL = "https://www.linkedin.com/in/belal-mohamed-ali/"
SERIES_TITLE = "SELECT * FROM Experience"
SERIES_SLUG = "select-from-experience"
SITE_URL = "https://belal-mohammed-dataanalyst.github.io"
MAX_OUTPUT_BYTES = 8_000_000
SIZE_PRESETS = {
    "square": (1080, 1080),
    "portrait": (1080, 1350),
    "landscape": (1200, 627),
}

REQUIRED_TOKENS = {
    "crimson-primary",
    "crimson-deep",
    "crimson-mid",
    "crimson-light",
    "crimson-pale",
    "crimson-blush",
    "bg-canvas",
    "bg-card",
    "border-subtle",
    "neutral-bar",
    "text-primary",
    "text-secondary",
    "text-muted",
    "status-positive-bg",
    "status-positive-text",
    "status-negative-text",
}

_TOKEN_PATTERN = re.compile(r"--([a-z][a-z0-9-]*)\s*:\s*(#[0-9a-fA-F]{6})\s*;")


def load_theme_tokens(stylesheet: Path = STYLESHEET) -> dict[str, str]:
    css = stylesheet.read_text(encoding="utf-8")
    tokens = {name: value.lower() for name, value in _TOKEN_PATTERN.findall(css)}
    missing = REQUIRED_TOKENS - tokens.keys()
    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"Stylesheet is missing design tokens: {names}")
    return tokens


THEME = load_theme_tokens()

BRAND_NAME = "Belal Mohamed"
BRAND_ROLE = "Senior BI Developer & Data Analyst"
