import csv
import json
from datetime import date
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from PIL import Image

from weekly_linkedin_card.src.caption import create_caption, create_hashtags
from weekly_linkedin_card.src.cli import build_parser
from weekly_linkedin_card.config import (
    LINKEDIN_PROFILE_URL,
    MAX_OUTPUT_BYTES,
    REQUIRED_TOKENS,
    SIZE_PRESETS,
    THEME,
)
from weekly_linkedin_card.src.generator import (
    load_history,
    record_edition,
    select_question,
    update_site_feed,
    write_history,
)
from weekly_linkedin_card.src.pdf import has_link_annotation, write_linked_pdf
from weekly_linkedin_card.data.questions import QUESTIONS
from weekly_linkedin_card.src.renderer import render_card
from weekly_linkedin_card.src.spreadsheet import FIELDS, log_card


def contrast_ratio(foreground: str, background: str) -> float:
    def luminance(color: str) -> float:
        channels = [int(color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
        linear = [
            channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
            for channel in channels
        ]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    lighter, darker = sorted(
        (luminance(foreground), luminance(background)), reverse=True
    )
    return (lighter + 0.05) / (darker + 0.05)


class WeeklyCardTests(unittest.TestCase):
    def test_square_is_the_default_cli_preset(self) -> None:
        self.assertEqual(build_parser().parse_args(["--dry-run"]).size, "square")
        for size in SIZE_PRESETS:
            with self.subTest(size=size):
                self.assertEqual(
                    build_parser().parse_args(["--size", size]).size, size
                )

    def test_captions_include_full_explanation_profile_url_and_relevant_hashtags(self) -> None:
        for question in QUESTIONS:
            with self.subTest(question=question.id):
                caption = create_caption(question)
                hashtags = [word for word in caption.split() if word.startswith("#")]
                self.assertGreaterEqual(len(hashtags), 3)
                self.assertLessEqual(len(hashtags), 5)
                self.assertIn("#BusinessIntelligence", hashtags)
                self.assertIn("#DataAnalytics", hashtags)
                self.assertIn("How to think about it:", caption)
                self.assertIn("BI example:", caption)
                self.assertIn(question.example, caption)
                self.assertIn(LINKEDIN_PROFILE_URL, caption)

    def test_csv_and_xlsx_queue_have_matching_columns_and_rows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            csv_path = root / "linkedin_queue.csv"
            xlsx_path = root / "linkedin_queue.xlsx"
            question = QUESTIONS[0]
            caption = create_caption(question)
            args = (
                question,
                date(2027, 1, 4),
                "archive/Jan 2027/sample-square.pdf",
                "archive/Jan 2027/sample-square.png",
                caption,
                csv_path,
                xlsx_path,
            )
            log_card(*args)
            log_card(*args)

            with csv_path.open(encoding="utf-8-sig", newline="") as source:
                reader = csv.DictReader(source)
                rows = list(reader)
                self.assertEqual(tuple(reader.fieldnames or ()), FIELDS)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["LinkedIn Caption (Copy/Paste)"], caption)
            self.assertEqual(rows[0]["Hashtags"], create_hashtags(question))
            self.assertEqual(rows[0]["PDF Path"], args[2])
            self.assertEqual(rows[0]["PNG Path"], args[3])
            self.assertEqual(rows[0]["Status"], "Ready for review")

            with ZipFile(xlsx_path) as workbook:
                self.assertIsNone(workbook.testzip())
                self.assertIn("xl/workbook.xml", workbook.namelist())
                self.assertIn("xl/worksheets/sheet1.xml", workbook.namelist())
                worksheet = ET.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
            namespace = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
            workbook_rows = []
            for row in worksheet.findall(".//x:sheetData/x:row", namespace):
                workbook_rows.append(
                    tuple(
                        cell.find("x:is/x:t", namespace).text or ""
                        for cell in row.findall("x:c", namespace)
                    )
                )
            self.assertEqual(workbook_rows[0], FIELDS)
            self.assertEqual(workbook_rows[1], tuple(rows[0][field] for field in FIELDS))

    def test_selects_an_unused_question_and_stops_after_bank_is_exhausted(self) -> None:
        history = {"recent": [QUESTIONS[0].id], "editions": []}

        self.assertEqual(select_question(QUESTIONS, history), QUESTIONS[1])
        with self.assertRaisesRegex(RuntimeError, "Add questions"):
            select_question(QUESTIONS, {"recent": [q.id for q in QUESTIONS]})

    def test_history_and_manifest_include_pdf_png_size_and_profile_url(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            history_path = root / "data" / "history.json"
            feed_path = root / "manifest.json"
            history = load_history(history_path)
            record_edition(
                history,
                QUESTIONS[0],
                date(2027, 1, 4),
                Path("archive/Jan 2027/test.png"),
                Path("archive/Jan 2027/test.pdf"),
                "square",
            )
            write_history(history, history_path)
            update_site_feed(history, feed_path)

            saved_history = json.loads(history_path.read_text(encoding="utf-8"))
            saved_feed = json.loads(feed_path.read_text(encoding="utf-8"))
            self.assertEqual(saved_history["recent"], [QUESTIONS[0].id])
            self.assertEqual(saved_feed["profile_url"], LINKEDIN_PROFILE_URL)
            self.assertEqual(saved_feed["series"], "SELECT * FROM Experience")
            self.assertEqual(saved_feed["editions"][0]["id"], QUESTIONS[0].id)
            self.assertEqual(
                saved_feed["editions"][0]["image"],
                "assets/cards/archive/Jan 2027/test.png",
            )
            self.assertEqual(
                saved_feed["editions"][0]["pdf"],
                "assets/cards/archive/Jan 2027/test.pdf",
            )
            self.assertEqual(saved_feed["editions"][0]["size"], "square")

    def test_feed_normalizes_package_relative_paths_and_orders_same_date(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            history = {
                "recent": [],
                "editions": [
                    {
                        "id": "previous",
                        "date": "2027-01-04",
                        "image": "archive/Jan 2027/previous.png",
                    },
                    {
                        "id": "latest",
                        "date": "2027-01-04",
                        "image": "archive/Jan 2027/latest.png",
                    },
                ],
            }
            feed_path = Path(directory) / "manifest.json"
            update_site_feed(history, feed_path)
            feed = json.loads(feed_path.read_text(encoding="utf-8"))

            self.assertEqual(
                feed["editions"][0]["image"],
                "assets/cards/archive/Jan 2027/latest.png",
            )
            self.assertEqual(feed["profile_url"], LINKEDIN_PROFILE_URL)
            self.assertEqual(feed["series"], "SELECT * FROM Experience")

    def test_every_question_fits_each_preset_with_safe_footer_margins(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            for question in QUESTIONS:
                for size, (expected_width, expected_height) in SIZE_PRESETS.items():
                    with self.subTest(question=question.id, size=size):
                        output = Path(directory) / f"{question.id}-{size}.png"
                        layout = render_card(question, output, date(2027, 1, 4), size)
                        with Image.open(output) as card:
                            self.assertEqual(card.size, (expected_width, expected_height))
                            self.assertEqual(card.format, "PNG")
                            self.assertEqual(card.getpixel((expected_width // 2, 20)), (255, 255, 255))
                        x0, y0, x1, y1 = layout.link_rect
                        self.assertGreaterEqual(x0, 64)
                        self.assertGreaterEqual(y0, 64)
                        self.assertLessEqual(x1, expected_width - 64)
                        self.assertLessEqual(y1, expected_height - 64)

    def test_linked_pdf_is_one_page_and_under_the_size_limit_for_every_preset(self) -> None:
        question = QUESTIONS[0]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for size, dimensions in SIZE_PRESETS.items():
                with self.subTest(size=size):
                    png_path = root / f"{size}.png"
                    pdf_path = root / f"{size}.pdf"
                    layout = render_card(question, png_path, date(2027, 1, 4), size)
                    write_linked_pdf(png_path, pdf_path, LINKEDIN_PROFILE_URL, layout.link_rect)

                    pdf_bytes = pdf_path.read_bytes()
                    self.assertTrue(has_link_annotation(pdf_path, LINKEDIN_PROFILE_URL))
                    self.assertIn(b"/Count 1", pdf_bytes)
                    self.assertIn(f"/Width {dimensions[0]} /Height {dimensions[1]}".encode(), pdf_bytes)
                    self.assertIn(b"/Subtype /Link", pdf_bytes)
                    x0, top0, x1, top1 = layout.link_rect
                    expected_rect = (
                        f"/Rect [{x0 * 0.75:.4f} {(dimensions[1] - top1) * 0.75:.4f} "
                        f"{x1 * 0.75:.4f} {(dimensions[1] - top0) * 0.75:.4f}]"
                    ).encode()
                    self.assertIn(expected_rect, pdf_bytes)
                    self.assertLess(png_path.stat().st_size, MAX_OUTPUT_BYTES)
                    self.assertLess(pdf_path.stat().st_size, MAX_OUTPUT_BYTES)

    def test_card_text_colors_meet_accessibility_contrast(self) -> None:
        self.assertEqual(set(THEME), REQUIRED_TOKENS)
        self.assertEqual(THEME["bg-canvas"], "#ffffff")
        self.assertEqual(THEME["bg-card"], "#ffffff")
        self.assertGreaterEqual(
            contrast_ratio(THEME["text-primary"], THEME["bg-canvas"]), 4.5
        )
        self.assertGreaterEqual(
            contrast_ratio(THEME["text-secondary"], THEME["bg-canvas"]), 4.5
        )
        self.assertGreaterEqual(
            contrast_ratio(THEME["crimson-deep"], THEME["bg-canvas"]), 4.5
        )
        self.assertGreaterEqual(
            contrast_ratio(THEME["text-primary"], THEME["crimson-blush"]), 4.5
        )
        self.assertGreaterEqual(
            contrast_ratio(THEME["bg-canvas"], THEME["crimson-primary"]), 3.0
        )
        self.assertGreaterEqual(
            contrast_ratio(THEME["crimson-primary"], THEME["crimson-blush"]), 3.0
        )


if __name__ == "__main__":
    unittest.main()
