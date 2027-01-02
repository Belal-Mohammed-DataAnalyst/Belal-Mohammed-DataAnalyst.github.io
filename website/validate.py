"""Validate links, assets, routes, and the card manifest in a built site."""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET


REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))
from weekly_linkedin_card.config import (  # noqa: E402
    LINKEDIN_PROFILE_URL,
    SERIES_TITLE,
    THEME,
)

EXPECTED_PAGES = {
    "index.html",
    "skills-experience.html",
    "projects-services.html",
    "blog-contact.html",
    "contact.html",
}
EXPECTED_NAVIGATION = (
    ("/#top", "BM"),
    ("/", "Home"),
    ("/skills-experience.html", "Experience"),
    ("/projects-services.html", "Projects"),
    ("/blog-contact.html", "My Blog"),
    ("/contact.html", "Contact Me"),
)


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.references: list[tuple[str, str]] = []
        self.ids: set[str] = set()
        self.nav_items: list[tuple[str, str]] = []
        self.in_nav = 0
        self.current_nav_item: tuple[str, list[str]] | None = None

    def handle_starttag(self, tag: str, attributes: list[tuple[str, str | None]]) -> None:
        values = dict(attributes)
        if "id" in values and values["id"]:
            self.ids.add(values["id"])
        if tag == "nav":
            self.in_nav += 1
        if self.in_nav and tag == "a":
            self.current_nav_item = (values.get("href") or "", [])
        for name in ("href", "src", "action", "poster"):
            value = values.get(name)
            if value:
                self.references.append((name, value))

    def handle_data(self, data: str) -> None:
        if self.current_nav_item is not None:
            self.current_nav_item[1].append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self.current_nav_item is not None:
            href, label_parts = self.current_nav_item
            self.nav_items.append((href, "".join(label_parts).strip()))
            self.current_nav_item = None
        if tag == "nav":
            self.in_nav = max(0, self.in_nav - 1)


def _local_target(site_root: Path, source: Path, reference: str) -> tuple[Path | None, str]:
    parsed = urlsplit(reference)
    if parsed.scheme or parsed.netloc or reference.startswith("data:"):
        return None, ""
    decoded_path = unquote(parsed.path)
    if not decoded_path:
        return source, parsed.fragment
    if decoded_path.startswith("/"):
        target = site_root / decoded_path.lstrip("/")
    else:
        target = source.parent / decoded_path
    if target.is_dir() or decoded_path.endswith("/"):
        target /= "index.html"
    return target.resolve(), parsed.fragment


def validate(site_root: Path) -> int:
    site_root = site_root.resolve()
    errors: list[str] = []
    pages = sorted(site_root.rglob("*.html"))
    if not pages:
        errors.append("No HTML pages found.")
    actual_pages = {page.relative_to(site_root).as_posix() for page in pages}
    if actual_pages != EXPECTED_PAGES:
        errors.append(
            "The site must contain exactly these five pages: "
            + ", ".join(sorted(EXPECTED_PAGES))
            + f"; found: {', '.join(sorted(actual_pages)) or '(none)'}."
        )
    if not (site_root / ".nojekyll").is_file():
        errors.append("Missing .nojekyll in the Pages artifact.")
    if THEME["bg-canvas"] != "#ffffff" or THEME["bg-card"] != "#ffffff":
        errors.append("Natural Crimson canvas and card surfaces must remain pure white.")
    if (
        THEME["crimson-primary"] != "#d94644"
        or THEME["crimson-blush"] != "#fdecec"
    ):
        errors.append("Natural Crimson primary and blush tokens must remain unchanged.")
    for page in pages:
        parser = PageParser()
        parser.feed(page.read_text(encoding="utf-8"))
        if tuple(parser.nav_items) != EXPECTED_NAVIGATION:
            errors.append(
                f"{page.relative_to(site_root)}: navigation must match the "
                "approved five-page titles and routes."
            )
        for attribute, reference in parser.references:
            if reference.startswith(("mailto:", "tel:", "javascript:", "data:")):
                continue
            target, fragment = _local_target(site_root, page, reference)
            if target is None:
                continue
            if not target.is_file():
                errors.append(f"{page.relative_to(site_root)}: missing {attribute} {reference}")
            elif fragment and target.suffix.lower() in (".html", ".htm"):
                target_parser = PageParser()
                target_parser.feed(target.read_text(encoding="utf-8"))
                if fragment not in target_parser.ids:
                    errors.append(f"{page.relative_to(site_root)}: missing fragment {reference}")

    for stylesheet in site_root.rglob("*.css"):
        content = stylesheet.read_text(encoding="utf-8")
        if re.search(r"prefers-color-scheme\s*:\s*dark", content, re.IGNORECASE):
            errors.append(f"{stylesheet.relative_to(site_root)}: dark mode is not allowed.")
        for match in re.finditer(r"url\((?:['\"]?)(.*?)(?:['\"]?)\)", content):
            reference = match.group(1).strip()
            if not reference or reference.startswith(("data:", "http:", "https:")):
                continue
            target, _ = _local_target(site_root, stylesheet, reference)
            if target is not None and not target.is_file():
                errors.append(f"{stylesheet.relative_to(site_root)}: missing CSS asset {reference}")

    manifest_path = site_root / "data" / "manifest.json"
    if not manifest_path.is_file():
        errors.append("Missing data/manifest.json.")
    else:
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if manifest.get("series") != SERIES_TITLE:
                errors.append(f"Manifest series title is not {SERIES_TITLE}.")
            if manifest.get("profile_url") != LINKEDIN_PROFILE_URL:
                errors.append("Manifest has an invalid LinkedIn profile URL.")
            editions = manifest.get("editions")
            if not isinstance(editions, list):
                errors.append("Manifest editions must be a list.")
            else:
                for edition in editions:
                    for kind in ("image", "pdf"):
                        asset = edition.get(kind)
                        if not asset:
                            errors.append(f"Manifest edition is missing {kind}: {edition.get('id')}")
                        elif not (site_root / unquote(asset)).is_file():
                            errors.append(f"Manifest {kind} asset does not exist: {asset}")
        except (OSError, json.JSONDecodeError, AttributeError) as error:
            errors.append(f"Could not validate manifest: {error}")

    project_data = site_root / "data" / "projects.js"
    if project_data.is_file():
        project_source = project_data.read_text(encoding="utf-8")
        for image_path in re.findall(r'"(projects/[^"]+\.(?:png|jpe?g|webp))"', project_source, re.I):
            if not (site_root / unquote(image_path)).is_file():
                errors.append(f"Project image does not exist: {image_path}")

    sitemap_path = site_root / "sitemap.xml"
    if sitemap_path.is_file():
        try:
            sitemap = ET.parse(sitemap_path)
            namespace = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            locations = sitemap.findall(".//s:loc", namespace)
            sitemap_paths = {
                (
                    Path(path.lstrip("/")).as_posix()
                    if path not in ("", "/")
                    else "index.html"
                )
                for path in (urlsplit(location.text or "").path for location in locations)
            }
            if len(locations) != len(EXPECTED_PAGES) or sitemap_paths != EXPECTED_PAGES:
                errors.append("Sitemap must list exactly the five published pages.")
            for location in locations:
                path = urlsplit(location.text or "").path
                target = site_root / unquote(path.lstrip("/"))
                if path.endswith("/") or not path:
                    target /= "index.html"
                if not target.is_file():
                    errors.append(f"Sitemap route does not exist: {location.text}")
        except ET.ParseError as error:
            errors.append(f"Invalid sitemap.xml: {error}")

    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors))
        return 1
    print(f"Validated {len(pages)} pages and the card manifest in {site_root}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site_root", type=Path, help="Built site directory to validate.")
    args = parser.parse_args()
    raise SystemExit(validate(args.site_root))


if __name__ == "__main__":
    main()
