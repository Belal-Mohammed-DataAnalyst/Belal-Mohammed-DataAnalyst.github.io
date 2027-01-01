from pathlib import Path
import zlib

from PIL import Image


def write_linked_pdf(
    image_path: Path,
    pdf_path: Path,
    profile_url: str,
    link_rect: tuple[int, int, int, int],
) -> None:
    with Image.open(image_path) as card:
        image = card.convert("RGB")
        width, height = image.size
        image_data = zlib.compress(image.tobytes(), level=9)

    page_width = width * 0.75
    page_height = height * 0.75
    x0, top0, x1, top1 = link_rect
    annotation_rect = (
        x0 * 0.75,
        (height - top1) * 0.75,
        x1 * 0.75,
        (height - top0) * 0.75,
    )
    escaped_url = profile_url.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    content = f"q\n{page_width:.4f} 0 0 {page_height:.4f} 0 0 cm\n/Im0 Do\nQ\n".encode(
        "ascii"
    )
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_width:.4f} "
            f"{page_height:.4f}] /Resources << /XObject << /Im0 4 0 R >> >> "
            f"/Contents 5 0 R /Annots [6 0 R] >>"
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
        (
            f"<< /Type /Annot /Subtype /Link /Rect "
            f"[{annotation_rect[0]:.4f} {annotation_rect[1]:.4f} "
            f"{annotation_rect[2]:.4f} {annotation_rect[3]:.4f}] "
            f"/Border [0 0 0] /H /I /Contents (Connect on LinkedIn) "
            f"/A << /S /URI /URI ({escaped_url}) >> >>"
        ).encode("ascii"),
    ]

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


def has_link_annotation(pdf_path: Path, profile_url: str) -> bool:
    pdf = pdf_path.read_bytes()
    escaped_url = profile_url.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    target = f"/S /URI /URI ({escaped_url})".encode("ascii")
    return (
        pdf.startswith(b"%PDF-")
        and b"/Count 1" in pdf
        and b"/Subtype /Link" in pdf
        and target in pdf
        and b"startxref" in pdf
    )
