"""Build a self-contained GitHub Pages site from website sources and card archive."""

import argparse
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tempfile


WEBSITE_DIR = Path(__file__).resolve().parent
REPO_ROOT = WEBSITE_DIR.parent
sys.path.insert(0, str(REPO_ROOT))

from weekly_linkedin_card.config import (  # noqa: E402
    ARCHIVE_DIR,
    LINKEDIN_PROFILE_URL,
    SERIES_SLUG,
    SERIES_TITLE,
    SITE_URL,
)


def _write_json_atomic(path: Path, data: dict) -> None:
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    with temporary_path.open("w", encoding="utf-8", newline="\n") as output:
        json.dump(data, output, ensure_ascii=False, indent=2)
        output.write("\n")
    temporary_path.replace(path)


def _edition_file(output: Path, relative_path: str) -> None:
    path = PurePosixPath(relative_path)
    if path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise ValueError(f"Manifest contains an unsafe card path: {relative_path}")
    if path.parts[:3] != ("assets", "cards", "archive") or len(path.parts) < 5:
        raise ValueError(f"Manifest contains an unsupported card path: {relative_path}")

    source = ARCHIVE_DIR.joinpath(*path.parts[3:])
    destination = output.joinpath(*path.parts)
    if not source.is_file():
        raise FileNotFoundError(f"Manifest card asset does not exist: {source}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def build(output: Path | None = None) -> Path:
    if output is None:
        output = Path(tempfile.mkdtemp(prefix="portfolio-site-"))
    else:
        output = output.resolve()
        if output.exists() and any(output.iterdir()):
            raise FileExistsError(f"Build output directory is not empty: {output}")
        output.mkdir(parents=True, exist_ok=True)

    if output == WEBSITE_DIR or output.is_relative_to(WEBSITE_DIR):
        raise ValueError("Build output must be outside the website source directory.")
    if output == ARCHIVE_DIR or output.is_relative_to(ARCHIVE_DIR):
        raise ValueError("Build output must be outside the card archive.")

    shutil.copytree(
        WEBSITE_DIR,
        output,
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns(
            "__pycache__", "*.pyc", "*.pyo", ".DS_Store", "build.py", "validate.py"
        ),
    )

    manifest_path = output / "data" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest.get("editions"), list):
        raise ValueError("Website manifest must contain an editions list.")
    manifest["series"] = SERIES_TITLE
    manifest["profile_url"] = LINKEDIN_PROFILE_URL
    for edition in manifest["editions"]:
        if not isinstance(edition, dict):
            raise ValueError("Each manifest edition must be an object.")
        for kind in ("image", "pdf"):
            asset_path = edition.get(kind)
            if asset_path:
                _edition_file(output, asset_path)
    _write_json_atomic(manifest_path, manifest)

    series_query, separator, series_name = SERIES_TITLE.rpartition(" ")
    if not separator or not series_query or not series_name:
        raise ValueError(f"Series title must contain a query and name: {SERIES_TITLE}")
    replacements = {
        "{{SERIES_TITLE}}": SERIES_TITLE,
        "{{SERIES_SLUG}}": SERIES_SLUG,
        "{{SERIES_QUERY}}": series_query,
        "{{SERIES_NAME}}": series_name,
        "{{LINKEDIN_PROFILE_URL}}": LINKEDIN_PROFILE_URL,
        "{{SITE_URL}}": SITE_URL,
    }
    unresolved = re.compile(r"\{\{[A-Z_]+\}\}")
    for page in output.rglob("*.html"):
        content = page.read_text(encoding="utf-8")
        for placeholder, value in replacements.items():
            content = content.replace(placeholder, value)
        if unresolved.search(content):
            raise ValueError(f"Unexpanded website placeholder in {page}")
        page.write_text(content, encoding="utf-8", newline="\n")

    series_template = output / "pages" / "series-template.html"
    series_page = output / "pages" / f"{SERIES_SLUG}.html"
    if not series_template.is_file() or series_page.exists():
        raise FileNotFoundError(f"Series page template or target is invalid: {series_page}")
    series_template.replace(series_page)
    for metadata_file in (output / "sitemap.xml", output / "robots.txt"):
        content = metadata_file.read_text(encoding="utf-8")
        for placeholder, value in replacements.items():
            content = content.replace(placeholder, value)
        if unresolved.search(content):
            raise ValueError(f"Unexpanded website placeholder in {metadata_file}")
        metadata_file.write_text(content, encoding="utf-8", newline="\n")

    print(f"Built website at {output}")
    print(f"Packaged card editions: {len(manifest['editions'])}")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        help="Destination directory (must be empty); omitted for a temporary build.",
    )
    args = parser.parse_args()
    build(args.output)


if __name__ == "__main__":
    main()
