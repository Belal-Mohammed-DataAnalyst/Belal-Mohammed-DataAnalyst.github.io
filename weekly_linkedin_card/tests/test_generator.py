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
from weekly_linkedin_card.src.cli import build_parser, terminal_safe_text
from weekly_linkedin_card.config import (
    BRAND_NAME,
    BRAND_ROLE,
    LINKEDIN_PROFILE_URL,
    MAX_OUTPUT_BYTES,
    REQUIRED_TOKENS,
    SERIES_TITLE,
    SIZE_PRESETS,
    THEME,
    WEBSITE_URL,
)
from weekly_linkedin_card.src.generator import (
    load_history,
    record_edition,
    select_question,
    update_site_feed,
    write_history,
)
from weekly_linkedin_card.src.pdf import has_link_annotations, write_linked_pdf
from weekly_linkedin_card.data.questions import (
    QUESTIONS,
    TOPIC_DEFINITIONS,
    topic_definition,
    topic_label,
)
from weekly_linkedin_card.src.renderer import (
    edition_label,
    render_card,
)
from weekly_linkedin_card.src.spreadsheet import FIELDS, LEGACY_FIELDS, log_card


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
        self.assertEqual(
            terminal_safe_text("Connect on LinkedIn →"),
            r"Connect on LinkedIn \u2192",
        )
        self.assertEqual(
            terminal_safe_text("Week 04 • Jan 2027"),
            r"Week 04 \u2022 Jan 2027",
        )
        for size in SIZE_PRESETS:
            with self.subTest(size=size):
                self.assertEqual(
                    build_parser().parse_args(["--size", size]).size, size
                )
        self.assertEqual(
            build_parser().parse_args(
                ["--question-id", "semantic-layer"]
            ).question_id,
            "semantic-layer",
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
                self.assertTrue(caption.endswith(f"— {BRAND_NAME}"))

    def test_author_role_website_url_and_jan_11_week_label(self) -> None:
        self.assertEqual(BRAND_NAME, "Belal Mohammed")
        self.assertEqual(BRAND_ROLE, "Senior BI Developer & Data Analyst")
        self.assertEqual(SERIES_TITLE, "SELECT * FROM Experience")
        self.assertEqual(WEBSITE_URL, "https://belal-mohammed-dataanalyst.github.io/")
        edition_date = date(2027, 1, 11)
        self.assertEqual(edition_date.weekday(), 0)
        self.assertEqual(edition_label(edition_date), "Week 02 • Jan 2027")
        self.assertEqual(edition_label(date(2027, 1, 25)), "Week 04 • Jan 2027")

    def test_topic_definition_exists_for_every_question_topic(self) -> None:
        topics = {question.topic for question in QUESTIONS}
        self.assertEqual(topics, set(TOPIC_DEFINITIONS))
        for topic in topics:
            with self.subTest(topic=topic):
                prompt, definition = topic_definition(topic)
                self.assertTrue(prompt.startswith("WHAT IS "))
                self.assertTrue(prompt.endswith("?"))
                self.assertTrue(definition)
        semantic_prompt, semantic_definition = topic_definition("Semantic models")
        self.assertEqual(semantic_prompt, "WHAT IS A SEMANTIC LAYER?")
        self.assertEqual(
            semantic_definition,
            "A business representation of corporate data that translates complex data schemas into user-friendly terms (like 'Revenue' or 'Active Customers'), providing a single source of truth across all BI tools.",
        )
        self.assertEqual(topic_label("Semantic models"), "SEMANTIC LAYER")

    def test_csv_and_xlsx_queue_have_matching_columns_and_rows(self) -> None:
        self.assertEqual(
            FIELDS[:11],
            (
                "Topic",
                "Week_Label",
                "Question",
                "Answer",
                "Key_Definition_Heading",
                "Key_Definition",
                "Key_Takeaway",
                "LinkedIn_URL",
                "Website_URL",
                "PDF_Path",
                "PNG_Path",
            ),
        )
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
            updated_args = (*args[:4], caption + "\nUpdated author", *args[5:])
            log_card(*updated_args)

            with csv_path.open(encoding="utf-8-sig", newline="") as source:
                reader = csv.DictReader(source)
                rows = list(reader)
                self.assertEqual(tuple(reader.fieldnames or ()), FIELDS)
            self.assertEqual(len(rows), 1)
            self.assertEqual(
                tuple(reader.fieldnames or ()),
                FIELDS,
            )
            self.assertEqual(
                rows[0]["LinkedIn Caption (Copy/Paste)"], caption + "\nUpdated author"
            )
            self.assertEqual(rows[0]["Hashtags"], create_hashtags(question))
            self.assertEqual(rows[0]["Week_Label"], "Week 01 • Jan 2027")
            self.assertEqual(rows[0]["Answer"], question.answer)
            self.assertEqual(rows[0]["Key_Definition_Heading"], "WHAT IS SQL?")
            self.assertEqual(rows[0]["Key_Definition"], topic_definition("SQL")[1])
            self.assertEqual(rows[0]["Key_Takeaway"], question.takeaway)
            self.assertEqual(rows[0]["LinkedIn_URL"], LINKEDIN_PROFILE_URL)
            self.assertEqual(rows[0]["Website_URL"], WEBSITE_URL)
            self.assertEqual(rows[0]["PDF_Path"], args[2])
            self.assertEqual(rows[0]["PNG_Path"], args[3])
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

    def test_legacy_queue_rows_migrate_to_the_required_schema(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            csv_path = root / "linkedin_queue.csv"
            xlsx_path = root / "linkedin_queue.xlsx"
            question = next(item for item in QUESTIONS if item.id == "semantic-layer")
            caption = create_caption(question)
            legacy_row = {
                "Week / Date": "2027-01-25",
                "Topic": question.topic,
                "Question": question.question,
                "Simple Answer": question.answer,
                "LinkedIn Caption (Copy/Paste)": caption,
                "Hashtags": create_hashtags(question),
                "PDF Path": "archive/Jan 2027/2027-01-25-semantic-layer-square.pdf",
                "PNG Path": "archive/Jan 2027/2027-01-25-semantic-layer-square.png",
                "Status": "Ready for review",
            }
            with csv_path.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=LEGACY_FIELDS)
                writer.writeheader()
                writer.writerow(legacy_row)

            log_card(
                question,
                date(2027, 1, 25),
                legacy_row["PDF Path"],
                legacy_row["PNG Path"],
                caption,
                csv_path,
                xlsx_path,
            )

            with csv_path.open(encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream)
                rows = list(reader)
                self.assertEqual(tuple(reader.fieldnames or ()), FIELDS)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["Topic"], "SEMANTIC LAYER")
            self.assertEqual(rows[0]["Week_Label"], "Week 04 • Jan 2027")
            self.assertEqual(
                rows[0]["Key_Definition_Heading"],
                "WHAT IS A SEMANTIC LAYER?",
            )
            self.assertEqual(
                rows[0]["Key_Definition"],
                topic_definition("Semantic models")[1],
            )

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
            self.assertEqual(saved_feed["author"], BRAND_NAME)
            self.assertEqual(saved_feed["role"], BRAND_ROLE)
            self.assertEqual(saved_feed["profile_url"], LINKEDIN_PROFILE_URL)
            self.assertEqual(saved_feed["website_url"], WEBSITE_URL)
            self.assertEqual(saved_feed["series"], SERIES_TITLE)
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
            self.assertEqual(feed["series"], SERIES_TITLE)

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
                            self.assertEqual(card.getpixel((0, 0)), (255, 255, 255))
                            self.assertEqual(card.getpixel((expected_width // 2, 20)), (255, 255, 255))
                        self.assertEqual(
                            tuple(link.label for link in layout.links),
                            ("Connect on LinkedIn →", "Visit Website →"),
                        )
                        self.assertEqual(
                            tuple(link.url for link in layout.links),
                            (LINKEDIN_PROFILE_URL, WEBSITE_URL),
                        )
                        for link in layout.links:
                            x0, y0, x1, y1 = link.rect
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
                    write_linked_pdf(png_path, pdf_path, layout.links)

                    pdf_bytes = pdf_path.read_bytes()
                    self.assertTrue(has_link_annotations(pdf_path, layout.links))
                    self.assertIn(b"/Count 1", pdf_bytes)
                    self.assertIn(
                        f"/Width {dimensions[0]} /Height {dimensions[1]}".encode(),
                        pdf_bytes,
                    )
                    self.assertIn(
                        f"/MediaBox [0 0 {dimensions[0]:.4f} {dimensions[1]:.4f}]".encode(),
                        pdf_bytes,
                    )
                    self.assertIn(
                        f"/CropBox [0 0 {dimensions[0]:.4f} {dimensions[1]:.4f}]".encode(),
                        pdf_bytes,
                    )
                    self.assertIn(b"/Subtype /Link", pdf_bytes)
                    for link in layout.links:
                        x0, top0, x1, top1 = link.rect
                        expected_rect = (
                            f"/Rect [{x0:.4f} {dimensions[1] - top1:.4f} "
                            f"{x1:.4f} {dimensions[1] - top0:.4f}]"
                        ).encode()
                        self.assertIn(expected_rect, pdf_bytes)
                        encoded_label = (
                            f"/Contents <FEFF{link.label.encode('utf-16-be').hex().upper()}>"
                        ).encode("ascii")
                        self.assertIn(encoded_label, pdf_bytes)
                        self.assertIn(f"/URI ({link.url})".encode(), pdf_bytes)
                    self.assertLess(png_path.stat().st_size, MAX_OUTPUT_BYTES)
                    self.assertLess(pdf_path.stat().st_size, MAX_OUTPUT_BYTES)

    def test_card_text_colors_meet_accessibility_contrast(self) -> None:
        self.assertEqual(set(THEME), REQUIRED_TOKENS)
        self.assertEqual(THEME["crimson-primary"], "#d94644")
        self.assertEqual(THEME["crimson-blush"], "#fdecec")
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
