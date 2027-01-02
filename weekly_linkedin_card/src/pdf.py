from pathlib import Path
import re
import zlib

from PIL import Image

from weekly_linkedin_card.src.renderer import CardLink


def _pdf_text_string(value: str) -> str:
    return f"<FEFF{value.encode('utf-16-be').hex().upper()}>"


def write_linked_pdf(
    image_path: Path,
    pdf_path: Path,
    links: tuple[CardLink, ...],
) -> None:
    if not links:
        raise ValueError("At least one clickable card link is required.")
    with Image.open(image_path) as card:
        image = card.convert("RGB")
        width, height = image.size
        image_data = zlib.compress(image.tobytes(), level=9)

    page_width = float(width)
    page_height = float(height)
    content = f"q\n{page_width:.4f} 0 0 {page_height:.4f} 0 0 cm\n/Im0 Do\nQ\n".encode(
        "ascii"
    )
    annotation_refs = " ".join(
        f"{object_number} 0 R"
        for object_number in range(6, 6 + len(links))
    )
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_width:.4f} "
            f"{page_height:.4f}] /CropBox [0 0 {page_width:.4f} "
            f"{page_height:.4f}] /Resources << /XObject << /Im0 4 0 R >> >> "
            f"/Contents 5 0 R /Annots [{annotation_refs}] >>"
        ).encode("ascii"),
        (
            f"<< /Type /XObject /Subtype /Image /Width {width} /Height {height} "
            f"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /FlateDecode "
            f"/Length {len(image_data)} >>\nstream\n"
        ).encode("ascii")
        + image_data
        + b"\nendstream",
        f"<< /Length {len(content)} >>\nstream\n".encode("ascii")
        + content
        + b"endstream",
    ]
    for link in links:
        x0, top0, x1, top1 = link.rect
        annotation_rect = (x0, height - top1, x1, height - top0)
        escaped_url = (
            link.url.replace("\\", "\\\\")
            .replace("(", "\\(")
            .replace(")", "\\)")
        )
        objects.append(
            (
                f"<< /Type /Annot /Subtype /Link /Rect "
                f"[{annotation_rect[0]:.4f} {annotation_rect[1]:.4f} "
                f"{annotation_rect[2]:.4f} {annotation_rect[3]:.4f}] "
                f"/Border [0 0 0] /H /I /Contents {_pdf_text_string(link.label)} "
                f"/A << /S /URI /URI ({escaped_url}) >> >>"
            ).encode("ascii")
        )

    pdf = bytearray(b"%PDF-1.7\n% LinkedIn card\n")
    offsets = [0]
    for object_number, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{object_number} 0 obj\n".encode("ascii"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")
    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF\n"
        ).encode("ascii")
    )
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_path.write_bytes(pdf)


def has_link_annotations(pdf_path: Path, links: tuple[CardLink, ...]) -> bool:
    pdf = pdf_path.read_bytes()
    annotations = re.search(rb"/Annots\s*\[([^\]]*)\]", pdf, re.DOTALL)
    if not annotations or len(re.findall(rb"\d+\s+\d+\s+R", annotations.group(1))) != len(links):
        return False
    if not pdf.startswith(b"%PDF-") or b"startxref" not in pdf:
        return False
    if pdf.count(b"/Subtype /Link") != len(links):
        return False
    for link in links:
        escaped_url = (
            link.url.replace("\\", "\\\\")
            .replace("(", "\\(")
            .replace(")", "\\)")
        )
        if (
            f"/Contents {_pdf_text_string(link.label)}".encode("ascii") not in pdf
            or f"/S /URI /URI ({escaped_url})".encode("ascii") not in pdf
        ):
            return False
    return True
