from dataclasses import dataclass
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from weekly_linkedin_card.config import (
    BRAND_NAME,
    BRAND_ROLE,
    LINKEDIN_PROFILE_URL,
    SIZE_PRESETS,
    THEME,
    WEBSITE_URL,
)
from weekly_linkedin_card.data.questions import Question, topic_definition, topic_label


@dataclass(frozen=True)
class CardLink:
    label: str
    url: str
    rect: tuple[int, int, int, int]


@dataclass(frozen=True)
class CardLayout:
    width: int
    height: int
    links: tuple[CardLink, ...]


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
    line_spacing_ratio: float | None = None,
) -> int:
    x, start_y = xy
    for font_size in range(size, minimum_size - 1, -1):
        font = _font(font_size, bold=bold, monospace=monospace)
        lines = _wrap(draw, text, font, max_width)
        line_height = max(
            font.getbbox(line or "Ag")[3] - font.getbbox(line or "Ag")[1]
            for line in lines
        )
        line_spacing = (
            max(0, round(font_size * line_spacing_ratio))
            if line_spacing_ratio is not None
            else spacing
        )
        total_height = len(lines) * line_height + max(0, len(lines) - 1) * line_spacing
        if total_height <= max_height:
            y = start_y
            for line in lines:
                draw.text((x, y), line, font=font, fill=color)
                y += line_height + line_spacing
            return start_y + total_height
    raise ValueError("Card text exceeds its layout area; shorten the question or answer.")


def _draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[int, int],
    font: ImageFont.FreeTypeFont,
    color: str,
    tracking: int,
) -> None:
    x, y = xy
    for index, character in enumerate(text):
        draw.text((x, y), character, font=font, fill=color)
        x += draw.textbbox((0, 0), character, font=font)[2]
        if index < len(text) - 1:
            x += tracking


def edition_label(edition_date: date) -> str:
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
    scale = min(width / 1080, height / 1080)
    vertical_scale = height / 1080
    footer_y = height - 132
    image = Image.new("RGB", (width, height), THEME["bg-canvas"])
    draw = ImageDraw.Draw(image)
    frame_inset = max(14, round(24 * scale))
    draw.rounded_rectangle(
        (
            frame_inset,
            frame_inset,
            width - frame_inset - 1,
            height - frame_inset - 1,
        ),
        radius=max(16, round(26 * scale)),
        outline=THEME["border-subtle"],
        width=1,
    )

    date_label = edition_label(edition_date)
    date_font = _font(max(14, round(21 * scale)))
    date_width = draw.textbbox((0, 0), date_label, font=date_font)[2]
    date_x = width - margin - date_width
    header_y = round(56 * vertical_scale)
    badge_height = max(28, round(46 * vertical_scale))
    badge_padding_x = max(12, round(24 * scale))
    badge_size = max(12, round(20 * scale))
    badge_text = topic_label(question.topic)
    badge_font = _font(badge_size, bold=True)
    badge_width = draw.textbbox((0, 0), badge_text, font=badge_font)[2] + 2 * badge_padding_x
    badge_limit = date_x - margin - 20
    while badge_width > badge_limit and badge_size > 12:
        badge_size -= 1
        badge_font = _font(badge_size, bold=True)
        badge_width = draw.textbbox((0, 0), badge_text, font=badge_font)[2] + 2 * badge_padding_x
    if badge_width > badge_limit:
        raise ValueError("Topic badge does not fit beside the edition label.")
    draw.rounded_rectangle(
        (margin, header_y, margin + badge_width, header_y + badge_height),
        radius=badge_height // 2,
        fill=THEME["crimson-primary"],
    )
    badge_box = draw.textbbox((0, 0), badge_text, font=badge_font)
    draw.text(
        (
            margin + badge_padding_x,
            header_y + (badge_height - (badge_box[3] - badge_box[1])) // 2 - badge_box[1],
        ),
        badge_text,
        font=badge_font,
        fill=THEME["bg-canvas"],
    )
    date_box = draw.textbbox((0, 0), date_label, font=date_font)
    date_y = header_y + (badge_height - (date_box[3] - date_box[1])) // 2 - date_box[1]
    draw.text((date_x, date_y), date_label, font=date_font, fill=THEME["text-secondary"])

    question_x = margin + 26
    question_y = round(136 * vertical_scale)
    question_width = width - question_x - margin
    takeaway_label = "KEY TAKEAWAY:"
    takeaway_size = max(14, round(26 * scale))
    takeaway_font = _font(takeaway_size, bold=True)
    takeaway_label_width = draw.textbbox((0, 0), takeaway_label, font=takeaway_font)[2]
    takeaway_body_width = draw.textbbox((0, 0), question.takeaway, font=takeaway_font)[2]
    takeaway_space = draw.textbbox((0, 0), " ", font=takeaway_font)[2]
    takeaway_padding_x = max(12, round(26 * scale))
    takeaway_inner_width = width - 2 * margin - 2 * takeaway_padding_x
    while (
        takeaway_label_width + takeaway_space + takeaway_body_width > takeaway_inner_width
        and takeaway_size > max(16, round(20 * scale))
    ):
        takeaway_size -= 1
        takeaway_font = _font(takeaway_size, bold=True)
        takeaway_label_width = draw.textbbox((0, 0), takeaway_label, font=takeaway_font)[2]
        takeaway_body_width = draw.textbbox((0, 0), question.takeaway, font=takeaway_font)[2]
        takeaway_space = draw.textbbox((0, 0), " ", font=takeaway_font)[2]
    inline_takeaway = (
        takeaway_label_width + takeaway_space + takeaway_body_width <= takeaway_inner_width
    )
    takeaway_line_box = takeaway_font.getbbox("Ag")
    takeaway_line_height = takeaway_line_box[3] - takeaway_line_box[1]
    takeaway_body_lines = _wrap(
        draw, question.takeaway, takeaway_font, takeaway_inner_width
    )
    takeaway_line_gap = max(3, round(4 * vertical_scale))
    takeaway_content_height = takeaway_line_height
    if not inline_takeaway:
        takeaway_content_height += takeaway_line_gap + len(takeaway_body_lines) * takeaway_line_height
        takeaway_content_height += max(0, len(takeaway_body_lines) - 1) * takeaway_line_gap
    takeaway_padding_y = max(12, round(22 * vertical_scale))
    takeaway_height = max(
        round(84 * vertical_scale),
        takeaway_content_height + 2 * takeaway_padding_y,
    )
    takeaway_gap = round(48 * vertical_scale)
    takeaway_bottom = footer_y - takeaway_gap
    takeaway_y = takeaway_bottom - takeaway_height
    content_bottom = takeaway_y - round(18 * vertical_scale)

    question_max_height = min(
        round(height * 0.24),
        content_bottom - question_y - round(350 * vertical_scale),
    )
    question_size = max(26, round(68 * scale))
    question_bottom = _draw_fitted(
        draw,
        question.question,
        (question_x, question_y),
        max_width=question_width,
        max_height=question_max_height,
        color=THEME["text-primary"],
        size=question_size,
        minimum_size=max(22, round(52 * scale)),
        bold=True,
        line_spacing_ratio=0.16,
    )
    draw.rounded_rectangle(
        (margin, question_y, margin + 4, question_bottom),
        radius=2,
        fill=THEME["crimson-primary"],
    )

    answer_label_y = question_bottom + round(56 * vertical_scale)
    answer_label_font = _font(max(13, round(20 * scale)), bold=True)
    _draw_tracked_text(
        draw,
        "ANSWER",
        (margin, answer_label_y),
        answer_label_font,
        THEME["crimson-primary"],
        max(1, round(answer_label_font.size * 0.06)),
    )
    answer_label_box = answer_label_font.getbbox("Ag")
    body_y = answer_label_y + answer_label_box[3] - answer_label_box[1] + round(16 * vertical_scale)
    definition_heading, definition_body = topic_definition(question.topic)
    definition_label_font = _font(max(13, round(20 * scale)), bold=True)
    definition_label_box = definition_label_font.getbbox("Ag")
    definition_label_height = definition_label_box[3] - definition_label_box[1]
    definition_gap = round(40 * vertical_scale)
    definition_body_gap = round(16 * vertical_scale)
    min_definition_body_height = round(80 * vertical_scale)
    answer_max_height = (
        content_bottom
        - body_y
        - definition_gap
        - definition_label_height
        - definition_body_gap
        - min_definition_body_height
    )
    answer_bottom = _draw_fitted(
        draw,
        question.answer,
        (margin, body_y),
        max_width=width - 2 * margin,
        max_height=answer_max_height,
        color=THEME["text-primary"],
        size=max(16, round(34 * scale)),
        minimum_size=max(13, round(24 * scale)),
        line_spacing_ratio=0.40,
    )

    definition_y = answer_bottom + definition_gap
    _draw_tracked_text(
        draw,
        definition_heading,
        (margin, definition_y),
        definition_label_font,
        THEME["crimson-primary"],
        max(1, round(definition_label_font.size * 0.04)),
    )
    definition_body_y = (
        definition_y + definition_label_height + definition_body_gap
    )
    _draw_fitted(
        draw,
        definition_body,
        (margin, definition_body_y),
        max_width=width - 2 * margin,
        max_height=content_bottom - definition_body_y,
        color=THEME["text-primary"],
        size=max(16, round(34 * scale)),
        minimum_size=max(12, round(22 * scale)),
        line_spacing_ratio=0.40,
    )

    draw.rounded_rectangle(
        (margin, takeaway_y, width - margin, takeaway_bottom),
        radius=max(10, round(16 * scale)),
        fill=THEME["crimson-blush"],
        outline=THEME["crimson-light"],
        width=1,
    )
    takeaway_x = margin + takeaway_padding_x
    takeaway_text_y = takeaway_y + (takeaway_height - takeaway_content_height) // 2
    if inline_takeaway:
        draw.text(
            (takeaway_x, takeaway_text_y),
            takeaway_label,
            font=takeaway_font,
            fill=THEME["crimson-primary"],
        )
        draw.text(
            (takeaway_x + takeaway_label_width + takeaway_space, takeaway_text_y),
            question.takeaway,
            font=takeaway_font,
            fill=THEME["text-primary"],
        )
    else:
        draw.text(
            (takeaway_x, takeaway_text_y),
            takeaway_label,
            font=takeaway_font,
            fill=THEME["crimson-primary"],
        )
        body_y = takeaway_text_y + takeaway_line_height + takeaway_line_gap
        for line in takeaway_body_lines:
            draw.text(
                (takeaway_x, body_y),
                line,
                font=takeaway_font,
                fill=THEME["text-primary"],
            )
            body_y += takeaway_line_height + takeaway_line_gap

    draw.line(
        (margin, footer_y, width - margin, footer_y),
        fill=THEME["border-subtle"],
        width=1,
    )
    footer_text = f"{BRAND_NAME} · {BRAND_ROLE}"
    button_font_size = max(12, round(19 * scale))
    button_padding = max(10, round(18 * scale))
    button_height = max(30, round(52 * vertical_scale))
    button_gap = max(6, round(12 * scale))
    link_specs = (
        ("Connect on LinkedIn →", LINKEDIN_PROFILE_URL),
        ("Visit Website →", WEBSITE_URL),
    )
    footer_text_size = max(18, round(21 * scale))
    while True:
        button_font = _font(button_font_size, bold=True)
        button_widths = tuple(
            draw.textbbox((0, 0), label, font=button_font)[2] + button_padding * 2
            for label, _ in link_specs
        )
        button_group_width = sum(button_widths) + button_gap * (len(link_specs) - 1)
        button_start = width - margin - button_group_width
        footer_text_font = _font(footer_text_size)
        footer_text_width = draw.textbbox((0, 0), footer_text, font=footer_text_font)[2]
        if footer_text_width <= button_start - margin - round(24 * scale):
            break
        if footer_text_size > 18:
            footer_text_size -= 1
        elif button_font_size > max(12, round(16 * scale)):
            button_font_size -= 1
        else:
            raise ValueError("Footer attribution does not fit beside the link pills.")

    button_x = button_start
    button_y = height - 64 - button_height
    links: list[CardLink] = []
    for (label, url), button_width in zip(link_specs, button_widths):
        button_rect = (
            button_x,
            button_y,
            button_x + button_width,
            button_y + button_height,
        )
        draw.rounded_rectangle(
            button_rect,
            radius=button_height // 2,
            fill=THEME["crimson-blush"],
            outline=THEME["crimson-light"],
            width=1,
        )
        label_box = draw.textbbox((0, 0), label, font=button_font)
        label_height = label_box[3] - label_box[1]
        draw.text(
            (
                button_x + button_padding,
                button_y + (button_height - label_height) // 2 - label_box[1],
            ),
            label,
            font=button_font,
            fill=THEME["crimson-primary"],
        )
        links.append(CardLink(label=label, url=url, rect=button_rect))
        button_x += button_width + button_gap

    footer_box = footer_text_font.getbbox(footer_text)
    footer_text_height = footer_box[3] - footer_box[1]
    draw.text(
        (
            margin,
            button_y + (button_height - footer_text_height) // 2 - footer_box[1],
        ),
        footer_text,
        font=footer_text_font,
        fill=THEME["text-secondary"],
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path, format="PNG", optimize=True, compress_level=9)
    return CardLayout(
        width=width,
        height=height,
        links=tuple(links),
    )
