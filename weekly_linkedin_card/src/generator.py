import json
from datetime import date
from pathlib import Path
from typing import Iterable

from weekly_linkedin_card.config import (
    BRAND_NAME,
    BRAND_ROLE,
    HISTORY_FILE,
    LINKEDIN_PROFILE_URL,
    PACKAGE_DIR,
    SERIES_TITLE,
    SITE_MANIFEST,
    WEBSITE_URL,
)
from weekly_linkedin_card.data.questions import Question


def load_history(path: Path = HISTORY_FILE) -> dict:
    if not path.exists():
        return {"recent": [], "editions": []}
    with path.open(encoding="utf-8") as history_file:
        data = json.load(history_file)
    if not isinstance(data, dict) or not isinstance(data.get("recent"), list):
        raise ValueError(f"History file has an invalid structure: {path}")
    data.setdefault("editions", [])
    return data


def select_question(questions: Iterable[Question], history: dict) -> Question:
    used_ids = set(history["recent"])
    for question in questions:
        if question.id not in used_ids:
            return question
    raise RuntimeError(
        "Every question is in recent history. Add questions to the bank before "
        "generating another edition."
    )


def record_edition(
    history: dict,
    question: Question,
    edition_date: date,
    image_path: Path,
    pdf_path: Path,
    size: str,
) -> None:
    edition = {
        "id": question.id,
        "date": edition_date.isoformat(),
        "topic": question.topic,
        "question": question.question,
        "answer": question.answer,
        "image": image_path.as_posix(),
        "pdf": pdf_path.as_posix(),
        "size": size,
    }
    recent = [item for item in history["recent"] if item != question.id]
    history["recent"] = (recent + [question.id])[-100:]
    history["editions"] = [
        item for item in history["editions"] if item.get("id") != question.id
    ]
    history["editions"].append(edition)


def write_history(history: dict, path: Path = HISTORY_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    _write_json(path, history)


def update_site_feed(history: dict, path: Path = SITE_MANIFEST) -> None:
    ordered_editions = sorted(
        enumerate(history["editions"]),
        key=lambda item: (item[1]["date"], item[0]),
        reverse=True,
    )
    editions = []
    for _, edition in ordered_editions:
        normalized = {**edition, "image": _site_asset_path(edition["image"])}
        if edition.get("pdf"):
            normalized["pdf"] = _site_asset_path(edition["pdf"])
        editions.append(normalized)
    _write_json(
        path,
        {
            "author": BRAND_NAME,
            "role": BRAND_ROLE,
            "series": SERIES_TITLE,
            "profile_url": LINKEDIN_PROFILE_URL,
            "website_url": WEBSITE_URL,
            "editions": editions,
        },
    )


def _site_asset_path(archive_path: str) -> str:
    path = Path(archive_path)
    if path.parts and path.parts[0] == PACKAGE_DIR.name:
        path = Path(*path.parts[1:])
    if not path.parts or path.parts[0] != "archive":
        raise ValueError(f"History contains an invalid archive path: {archive_path}")
    return (Path("assets") / "cards" / path).as_posix()


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    with temporary_path.open("w", encoding="utf-8", newline="\n") as json_file:
        json.dump(data, json_file, ensure_ascii=False, indent=2)
        json_file.write("\n")
    temporary_path.replace(path)
