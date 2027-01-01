import argparse
from datetime import date

from weekly_linkedin_card.config import (
    ARCHIVE_DIR,
    HISTORY_FILE,
    LINKEDIN_PROFILE_URL,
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
from weekly_linkedin_card.src.pdf import has_link_annotation, write_linked_pdf
from weekly_linkedin_card.src.renderer import render_card
from weekly_linkedin_card.src.spreadsheet import log_card


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Create a review-ready LinkedIn BI card; never posts to LinkedIn."
    )
    delivery = parser.add_mutually_exclusive_group()
    delivery.add_argument(
        "--dry-run",
        action="store_true",
        help="Only save the image and caption locally (the default).",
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
    return parser


def main() -> None:
    args = build_parser().parse_args()
    edition_date = args.date
    history = load_history(HISTORY_FILE)
    question = select_question(QUESTIONS, history)
    slug = f"{edition_date.isoformat()}-{question.id}-{args.size}"
    month_dir = ARCHIVE_DIR / edition_date.strftime("%b %Y")
    image_path = month_dir / f"{slug}.png"
    pdf_path = month_dir / f"{slug}.pdf"
    caption_path = month_dir / f"{slug}.txt"

    layout = render_card(question, image_path, edition_date, args.size)
    write_linked_pdf(image_path, pdf_path, LINKEDIN_PROFILE_URL, layout.link_rect)
    if not has_link_annotation(pdf_path, LINKEDIN_PROFILE_URL):
        raise ValueError("Generated PDF does not contain the configured profile hyperlink.")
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
    for output in (image_path, pdf_path):
        output_size = output.stat().st_size
        print(
            f"{output.suffix[1:].upper()}: {layout.width}x{layout.height}, "
            f"{output_size / 1024:.1f} KB ({output_size / 1024 / 1024:.3f} MB)"
        )
    print(f"Verified embedded PDF hyperlink: {LINKEDIN_PROFILE_URL}")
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
