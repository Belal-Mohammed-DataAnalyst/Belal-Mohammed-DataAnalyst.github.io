import argparse
from datetime import date

from weekly_linkedin_card.config import (
    ARCHIVE_DIR,
    HISTORY_FILE,
    MAX_OUTPUT_BYTES,
    PACKAGE_DIR,
    SERIES_TITLE,
    SIZE_PRESETS,
)
from weekly_linkedin_card.data.questions import QUESTIONS
from weekly_linkedin_card.src.caption import create_caption
from weekly_linkedin_card.src.delivery import SMTPReviewSender
from weekly_linkedin_card.src.generator import (
    load_history,
    record_edition,
    select_question,
    update_site_feed,
    write_history,
)
from weekly_linkedin_card.src.pdf import has_link_annotations, write_linked_pdf
from weekly_linkedin_card.src.renderer import edition_label, render_card
from weekly_linkedin_card.src.spreadsheet import log_card


def terminal_safe_text(value: str) -> str:
    return value.encode("ascii", errors="backslashreplace").decode("ascii")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Create a review-ready LinkedIn BI card; never posts to LinkedIn."
    )
    delivery = parser.add_mutually_exclusive_group()
    delivery.add_argument(
        "--dry-run",
        action="store_true",
        help="Render local files only; never email or post (the default).",
    )
    delivery.add_argument(
        "--send-review-email",
        action="store_true",
        help="Email the image and caption to the configured human reviewer.",
    )
    parser.add_argument(
        "--update-site",
        action="store_true",
        help="Refresh the website data manifest for the archive.",
    )
    parser.add_argument(
        "--date",
        type=date.fromisoformat,
        default=date.today(),
        help="Edition date in YYYY-MM-DD format (defaults to today).",
    )
    parser.add_argument(
        "--size",
        choices=tuple(SIZE_PRESETS),
        default="square",
        help="Card preset: square (1080x1080), portrait (1080x1350), or landscape (1200x627).",
    )
    parser.add_argument(
        "--question-id",
        choices=tuple(question.id for question in QUESTIONS),
        help="Render a specific question from the bank instead of selecting the next unused one.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    edition_date = args.date
    history = load_history(HISTORY_FILE)
    question = (
        next(question for question in QUESTIONS if question.id == args.question_id)
        if args.question_id
        else select_question(QUESTIONS, history)
    )
    slug = f"{edition_date.isoformat()}-{question.id}-{args.size}"
    month_dir = ARCHIVE_DIR / edition_date.strftime("%b %Y")
    image_path = month_dir / f"{slug}.png"
    pdf_path = month_dir / f"{slug}.pdf"
    caption_path = month_dir / f"{slug}.txt"

    layout = render_card(question, image_path, edition_date, args.size)
    write_linked_pdf(image_path, pdf_path, layout.links)
    if not has_link_annotations(pdf_path, layout.links):
        raise ValueError("Generated PDF does not contain all configured footer hyperlinks.")
    for output in (image_path, pdf_path):
        if output.stat().st_size >= MAX_OUTPUT_BYTES:
            raise ValueError(f"Generated file exceeds the 8 MB limit: {output}")

    caption = create_caption(question)
    caption_path.write_text(caption + "\n", encoding="utf-8")
    relative_image_path = image_path.relative_to(PACKAGE_DIR)
    relative_pdf_path = pdf_path.relative_to(PACKAGE_DIR)
    log_card(
        question,
        edition_date,
        relative_pdf_path.as_posix(),
        relative_image_path.as_posix(),
        caption,
    )
    record_edition(
        history,
        question,
        edition_date,
        relative_image_path,
        relative_pdf_path,
        args.size,
    )
    write_history(history)
    if args.update_site:
        update_site_feed(history)

    print(f"Generated card: {image_path}")
    print(f"Generated PDF: {pdf_path}")
    print(f"Generated caption: {caption_path}")
    print(
        f"Edition: {terminal_safe_text(edition_label(edition_date))}; "
        f"aspect ratio {layout.width / layout.height:.2f}"
    )
    print(
        f"PNG dimensions: {layout.width} x {layout.height} px; "
        f"file size {image_path.stat().st_size} bytes"
    )
    print(
        f"PDF MediaBox/CropBox: [0 0 {layout.width} {layout.height}] pt; "
        f"file size {pdf_path.stat().st_size} bytes"
    )
    for output in (image_path, pdf_path):
        output_size = output.stat().st_size
        print(
            f"{output.suffix[1:].upper()} limit check: "
            f"{output_size / 1024:.1f} KB ({output_size / 1024 / 1024:.3f} MB)"
        )
    for link in layout.links:
        label = terminal_safe_text(link.label)
        print(f"Verified embedded PDF hyperlink ({label}): {link.url}")
    if args.send_review_email:
        sender = SMTPReviewSender()
        sender.send(
            f"{SERIES_TITLE} review: {question.topic}", caption, pdf_path, image_path
        )
        print("Review email sent. The card has not been posted to LinkedIn.")
    else:
        print("Dry run: no email sent and nothing posted to LinkedIn.")


if __name__ == "__main__":
    main()
