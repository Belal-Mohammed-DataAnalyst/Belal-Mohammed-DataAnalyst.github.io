from dataclasses import dataclass
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from weekly_linkedin_card.config import SIZE_PRESETS, THEME
from weekly_linkedin_card.data.questions import Question


@dataclass(frozen=True)
class CardLayout:
    width: int
    height: int
    link_rect: tuple[int, int, int, int]


def _font(
    size: int, bold: bool = False, monospace: bool = False
) -> ImageFont.FreeTypeFont:
    if monospace:
        candidates = (
            r"C:\Windows\Fonts\consola.ttf",
            "C:/Windows/Fonts/consola.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        )
    elif bold:
        candidates = (
            r"C:\Windows\Fonts\segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        )
    else:
        candidates = (
            r"C:\Windows\Fonts\segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        )
    for candidate in candidates:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size=size)
    raise FileNotFoundError(
        "No supported font found. Install Segoe UI, Arial, or DejaVu Sans."
    )


def _wrap(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> list[str]:
    lines: list[str] = []
    for paragraph in text.splitlines() or [""]:
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        current = ""
        for word in words:
            fragments = [word]
            while draw.textbbox((0, 0), fragments[-1], font=font)[2] > max_width:
                fragment = fragments.pop()
                split_at = max(1, len(fragment) // 2)
                fragments.extend((fragment[:split_at], fragment[split_at:]))
            for fragment in fragments:
                candidate = f"{current} {fragment}".strip()
                if current and draw.textbbox((0, 0), candidate, font=font)[2] > max_width:
                    lines.append(current)
                    current = fragment
                else:
                    current = candidate
        lines.append(current)
    return lines


def _draw_fitted(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[int, int],
    max_width: int,
    max_height: int,
    color: str,
    size: int,
    minimum_size: int,
    bold: bool = False,
    monospace: bool = False,
    spacing: int = 8,
) -> int:
    x, start_y = xy
    for font_size in range(size, minimum_size - 1, -1):
        font = _font(font_size, bold=bold, monospace=monospace)
        lines = _wrap(draw, text, font, max_width)
        line_height = max(
            font.getbbox(line or "Ag")[3] - font.getbbox(line or "Ag")[1]
            for line in lines
        )
        total_height = len(lines) * line_height + max(0, len(lines) - 1) * spacing
        if total_height <= max_height:
            y = start_y
            for line in lines:
                draw.text((x, y), line, font=font, fill=color)
                y += line_height + spacing
            return start_y + total_height
    raise ValueError("Card text exceeds its layout area; shorten the question or answer.")


def _edition_label(edition_date: date) -> str:
    _, iso_week, _ = edition_date.isocalendar()
    return f"Week {iso_week:02d} • {edition_date.strftime('%b %Y')}"


def render_card(
    question: Question,
    output_path: Path,
    edition_date: date,
    size: str = "square",
) -> CardLayout:
    if size not in SIZE_PRESETS:
        raise ValueError(f"Unknown card size {size!r}; choose from {', '.join(SIZE_PRESETS)}.")
    width, height = SIZE_PRESETS[size]
    margin = 64
    footer_y = height - 132
    scale = min(width / 1080, height / 1080)
    image = Image.new("RGB", (width, height), THEME["bg-canvas"])
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        (12, 12, width - 13, height - 13),
        radius=24,
        outline=THEME["border-subtle"],
        width=1,
    )

    date_label = _edition_label(edition_date)
    date_font = _font(max(16, round(18 * scale)))
    date_width = draw.textbbox((0, 0), date_label, font=date_font)[2]
    date_x = width - margin - date_width
    draw.text((date_x, 74), date_label, font=date_font, fill=THEME["text-secondary"])

    topic_labels = {
        "Dimensional modeling": "DATA MODELING",
        "Statistical pitfalls": "STATISTICS",
        "Semantic models": "SEMANTIC LAYER",
    }
    badge_text = topic_labels.get(question.topic, question.topic.upper())
    badge_size = 20
    badge_font = _font(badge_size, bold=True)
    badge_width = draw.textbbox((0, 0), badge_text, font=badge_font)[2] + 32
    badge_limit = date_x - margin - 20
    while badge_width > badge_limit and badge_size > 18:
        badge_size -= 1
        badge_font = _font(badge_size, bold=True)
        badge_width = draw.textbbox((0, 0), badge_text, font=badge_font)[2] + 32
    if badge_width > badge_limit:
        raise ValueError("Topic badge does not fit beside the edition label.")
    draw.rounded_rectangle(
        (margin, 64, margin + badge_width, 108),
        radius=18,
        fill=THEME["crimson-primary"],
    )
    draw.text(
        (margin + 16, 74),
        badge_text,
        font=badge_font,
        fill=THEME["bg-canvas"],
    )

    question_x = margin + 24
    question_y = 140
    question_width = width - question_x - margin
    question_max_height = min(
        int(height * 0.30),
        footer_y - question_y - (230 if question.code else 170),
    )
    question_size = max(30, round(62 * scale))
    question_bottom = _draw_fitted(
        draw,
        question.question,
        (question_x, question_y),
        max_width=question_width,
        max_height=question_max_height,
        color=THEME["text-primary"],
        size=question_size,
        minimum_size=max(26, round(42 * scale)),
        bold=True,
        spacing=max(6, round(10 * scale)),
    )
    draw.rounded_rectangle(
        (margin, question_y, margin + 3, question_bottom),
        radius=2,
        fill=THEME["crimson-primary"],
    )

    answer_label_y = question_bottom + 18
    answer_label_font = _font(max(16, round(21 * scale)), bold=True)
    draw.text(
        (margin, answer_label_y),
        "THE SHORT ANSWER",
        font=answer_label_font,
        fill=THEME["text-secondary"],
    )
    body_y = answer_label_y + 31
    content_bottom = footer_y - 16
    takeaway_height = max(54, round(66 * scale))
    code_height = max(76, min(112, round(108 * scale))) if question.code else 0
    block_gaps = 24 if question.code else 16
    answer_max_height = content_bottom - body_y - takeaway_height - code_height - block_gaps
    answer_bottom = _draw_fitted(
        draw,
        question.answer,
        (margin, body_y),
        max_width=width - 2 * margin,
        max_height=answer_max_height,
        color=THEME["text-primary"],
        size=max(18, round(30 * scale)),
        minimum_size=max(15, round(19 * scale)),
        spacing=max(4, round(8 * scale)),
    )

    next_y = answer_bottom + 12
    if question.code:
        code_top = next_y
        code_bottom = code_top + code_height
        draw.rounded_rectangle(
            (margin, code_top, width - margin, code_bottom),
            radius=12,
            fill=THEME["crimson-blush"],
            outline=THEME["crimson-light"],
            width=1,
        )
        _draw_fitted(
            draw,
            question.code,
            (margin + 16, code_top + 10),
            max_width=width - 2 * margin - 32,
            max_height=code_height - 20,
            color=THEME["text-primary"],
            size=max(15, round(19 * scale)),
            minimum_size=max(13, round(15 * scale)),
            monospace=True,
            spacing=2,
        )
        next_y = code_bottom + 12

    remaining_space = content_bottom - next_y - takeaway_height
    takeaway_y = next_y + max(0, remaining_space // 2)
    takeaway_bottom = takeaway_y + takeaway_height
    if takeaway_bottom > content_bottom:
        raise ValueError("Answer and takeaway cannot both fit in the card layout.")
    draw.rounded_rectangle(
        (margin, takeaway_y, width - margin, takeaway_bottom),
        radius=12,
        fill=THEME["crimson-blush"],
        outline=THEME["crimson-light"],
        width=1,
    )
    _draw_fitted(
        draw,
        f"KEY TAKEAWAY  {question.takeaway}",
        (margin + 16, takeaway_y + 10),
        max_width=width - 2 * margin - 32,
        max_height=takeaway_height - 20,
        color=THEME["text-primary"],
        size=max(16, round(20 * scale)),
        minimum_size=max(14, round(16 * scale)),
        bold=True,
        spacing=3,
    )

    draw.line(
        (margin, footer_y, width - margin, footer_y),
        fill=THEME["border-subtle"],
        width=1,
    )
    footer_text = "Belal Mohamed · Senior BI Developer & Data Analyst"
    footer_font = _font(max(16, round(18 * scale)))
    button_font = _font(19, bold=True)
    button_text = "Connect on LinkedIn →"
    button_text_width = draw.textbbox((0, 0), button_text, font=button_font)[2]
    button_width = button_text_width + 36
    button_height = 44
    button_x = width - margin - button_width
    button_y = height - margin - button_height
    draw.rounded_rectangle(
        (button_x, button_y, button_x + button_width, button_y + button_height),
        radius=20,
        fill=THEME["crimson-blush"],
        outline=THEME["crimson-light"],
        width=1,
    )
    button_text_height = button_font.getbbox(button_text)[3]
    draw.text(
        (button_x + 18, button_y + (button_height - button_text_height) // 2 - 1),
        button_text,
        font=button_font,
        fill=THEME["crimson-primary"],
    )
    footer_text_size = max(16, round(18 * scale))
    footer_text_font = footer_font
    footer_text_width = draw.textbbox((0, 0), footer_text, font=footer_text_font)[2]
    while footer_text_width > button_x - margin - 24 and footer_text_size > 15:
        footer_text_size -= 1
        footer_text_font = _font(footer_text_size)
        footer_text_width = draw.textbbox((0, 0), footer_text, font=footer_text_font)[2]
    if footer_text_width > button_x - margin - 24:
        raise ValueError("Footer attribution does not fit beside the profile button.")
    footer_text_height = footer_text_font.getbbox(footer_text)[3]
    draw.text(
        (margin, button_y + (button_height - footer_text_height) // 2 - 1),
        footer_text,
        font=footer_text_font,
        fill=THEME["text-secondary"],
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path, format="PNG", optimize=True, compress_level=9)
    return CardLayout(
        width=width,
        height=height,
        link_rect=(button_x, button_y, button_x + button_width, button_y + button_height),
    )
