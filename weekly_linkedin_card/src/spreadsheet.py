import csv
from datetime import date
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

from weekly_linkedin_card.config import (
    LINKEDIN_PROFILE_URL,
    QUEUE_CSV,
    QUEUE_XLSX,
    WEBSITE_URL,
)
from weekly_linkedin_card.data.questions import QUESTIONS, Question, topic_definition, topic_label
from weekly_linkedin_card.src.renderer import edition_label
from weekly_linkedin_card.src.caption import create_hashtags


FIELDS = (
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
    "LinkedIn Caption (Copy/Paste)",
    "Hashtags",
    "Status",
)
LEGACY_FIELDS = (
    "Week / Date",
    "Topic",
    "Question",
    "Simple Answer",
    "LinkedIn Caption (Copy/Paste)",
    "Hashtags",
    "PDF Path",
    "PNG Path",
    "Status",
)

_MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
_OFFICE_REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_PACKAGE_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
_CONTENT_TYPES_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
_XML_NS = "http://www.w3.org/XML/1998/namespace"
ET.register_namespace("", _MAIN_NS)
ET.register_namespace("r", _OFFICE_REL_NS)


def log_card(
    question: Question,
    edition_date: date,
    pdf_path: str,
    png_path: str,
    caption: str,
    csv_path: Path = QUEUE_CSV,
    xlsx_path: Path = QUEUE_XLSX,
) -> None:
    row = _queue_row(
        question,
        edition_date,
        pdf_path,
        png_path,
        caption,
        create_hashtags(question),
        "Ready for review",
    )
    rows = _read_rows(csv_path)
    matching_row = next(
        (
            index
            for index, existing in enumerate(rows)
            if existing["Week_Label"] == row["Week_Label"]
            and existing["PDF_Path"] == row["PDF_Path"]
        ),
        None,
    )
    if matching_row is None:
        rows.append(row)
    else:
        rows[matching_row] = row
    _write_csv(rows, csv_path)
    _write_xlsx(rows, xlsx_path)


def _queue_row(
    question: Question,
    edition_date: date,
    pdf_path: str,
    png_path: str,
    caption: str,
    hashtags: str,
    status: str,
) -> dict[str, str]:
    definition_heading, definition = topic_definition(question.topic)
    return {
        "Topic": topic_label(question.topic),
        "Week_Label": edition_label(edition_date),
        "Question": question.question,
        "Answer": question.answer,
        "Key_Definition_Heading": definition_heading,
        "Key_Definition": definition,
        "Key_Takeaway": question.takeaway,
        "LinkedIn_URL": LINKEDIN_PROFILE_URL,
        "Website_URL": WEBSITE_URL,
        "PDF_Path": pdf_path,
        "PNG_Path": png_path,
        "LinkedIn Caption (Copy/Paste)": caption,
        "Hashtags": hashtags,
        "Status": status,
    }


def _migrate_legacy_row(row: dict[str, str]) -> dict[str, str]:
    question = next(
        (
            item
            for item in QUESTIONS
            if item.topic == row["Topic"]
            and item.question == row["Question"]
            and item.answer == row["Simple Answer"]
        ),
        None,
    )
    if question is None:
        raise ValueError(
            "Legacy queue row does not match a question in the card bank: "
            f"{row.get('Question', '(missing question)')}"
        )
    try:
        edition_date = date.fromisoformat(row["Week / Date"])
    except ValueError as error:
        raise ValueError(
            f"Legacy queue row has an invalid Week / Date: {row['Week / Date']!r}"
        ) from error
    return _queue_row(
        question,
        edition_date,
        row["PDF Path"],
        row["PNG Path"],
        row["LinkedIn Caption (Copy/Paste)"],
        row["Hashtags"],
        row["Status"],
    )


def _read_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        headers = tuple(reader.fieldnames or ())
        if headers == FIELDS:
            return list(reader)
        if headers == LEGACY_FIELDS:
            return [_migrate_legacy_row(row) for row in reader]
        raise ValueError(f"Queue CSV has unexpected columns: {path}")


def _write_csv(rows: list[dict[str, str]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w",
        encoding="utf-8-sig",
        newline="",
        delete=False,
        dir=path.parent,
        suffix=".tmp",
    ) as temporary:
        writer = csv.DictWriter(temporary, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
        temporary_path = Path(temporary.name)
    temporary_path.replace(path)


def _tag(parent: ET.Element, name: str) -> str:
    return f"{{{_MAIN_NS}}}{name}"


def _column_name(number: int) -> str:
    letters = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


def _worksheet_xml(rows: list[dict[str, str]]) -> bytes:
    sheet = ET.Element(_tag(ET.Element("worksheet"), "worksheet"))
    views = ET.SubElement(sheet, _tag(sheet, "sheetViews"))
    view = ET.SubElement(views, _tag(sheet, "sheetView"), {"workbookViewId": "0"})
    ET.SubElement(
        view,
        _tag(sheet, "pane"),
        {"ySplit": "1", "topLeftCell": "A2", "activePane": "bottomLeft", "state": "frozen"},
    )
    ET.SubElement(sheet, _tag(sheet, "sheetFormatPr"), {"defaultRowHeight": "18"})
    widths = (24, 24, 56, 64, 34, 100, 60, 48, 48, 52, 52, 80, 38, 20)
    columns = ET.SubElement(sheet, _tag(sheet, "cols"))
    for index, width in enumerate(widths, start=1):
        ET.SubElement(
            columns,
            _tag(sheet, "col"),
            {"min": str(index), "max": str(index), "width": str(width), "customWidth": "1"},
        )
    sheet_data = ET.SubElement(sheet, _tag(sheet, "sheetData"))
    all_rows = [FIELDS] + [tuple(row[field] for field in FIELDS) for row in rows]
    for row_number, values in enumerate(all_rows, start=1):
        row_element = ET.SubElement(sheet_data, _tag(sheet, "row"), {"r": str(row_number)})
        for column_number, value in enumerate(values, start=1):
            cell = ET.SubElement(
                row_element,
                _tag(sheet, "c"),
                {
                    "r": f"{_column_name(column_number)}{row_number}",
                    "t": "inlineStr",
                    "s": "1" if row_number == 1 else "2",
                },
            )
            inline = ET.SubElement(cell, _tag(sheet, "is"))
            text = ET.SubElement(inline, _tag(sheet, "t"), {f"{{{_XML_NS}}}space": "preserve"})
            text.text = str(value)
    last_row = len(all_rows)
    ET.SubElement(
        sheet,
        _tag(sheet, "autoFilter"),
        {"ref": f"A1:{_column_name(len(FIELDS))}{last_row}"},
    )
    return ET.tostring(sheet, encoding="utf-8", xml_declaration=True)


def _styles_xml() -> bytes:
    styles = ET.Element(_tag(ET.Element("styleSheet"), "styleSheet"))
    fonts = ET.SubElement(styles, _tag(styles, "fonts"), {"count": "2"})
    font = ET.SubElement(fonts, _tag(styles, "font"))
    ET.SubElement(font, _tag(styles, "sz"), {"val": "11"})
    ET.SubElement(font, _tag(styles, "name"), {"val": "Calibri"})
    header_font = ET.SubElement(fonts, _tag(styles, "font"))
    ET.SubElement(header_font, _tag(styles, "b"))
    ET.SubElement(header_font, _tag(styles, "color"), {"rgb": "FFFFFFFF"})
    ET.SubElement(header_font, _tag(styles, "sz"), {"val": "11"})
    ET.SubElement(header_font, _tag(styles, "name"), {"val": "Calibri"})

    fills = ET.SubElement(styles, _tag(styles, "fills"), {"count": "2"})
    ET.SubElement(fills, _tag(styles, "fill")).append(ET.Element(_tag(styles, "patternFill"), {"patternType": "none"}))
    solid_fill = ET.SubElement(fills, _tag(styles, "fill"))
    pattern = ET.SubElement(solid_fill, _tag(styles, "patternFill"), {"patternType": "solid"})
    ET.SubElement(pattern, _tag(styles, "fgColor"), {"rgb": "FFD94644"})
    ET.SubElement(pattern, _tag(styles, "bgColor"), {"indexed": "64"})

    borders = ET.SubElement(styles, _tag(styles, "borders"), {"count": "2"})
    ET.SubElement(borders, _tag(styles, "border"))
    border = ET.SubElement(borders, _tag(styles, "border"))
    for side in ("left", "right", "top", "bottom"):
        side_element = ET.SubElement(border, _tag(styles, side), {"style": "thin"})
        ET.SubElement(side_element, _tag(styles, "color"), {"rgb": "FFE5E7EB"})

    cell_style_xfs = ET.SubElement(styles, _tag(styles, "cellStyleXfs"), {"count": "1"})
    ET.SubElement(cell_style_xfs, _tag(styles, "xf"), {"numFmtId": "0", "fontId": "0", "fillId": "0", "borderId": "0"})
    cell_xfs = ET.SubElement(styles, _tag(styles, "cellXfs"), {"count": "3"})
    ET.SubElement(cell_xfs, _tag(styles, "xf"), {"numFmtId": "0", "fontId": "0", "fillId": "0", "borderId": "0", "xfId": "0"})
    header_style = ET.SubElement(
        cell_xfs,
        _tag(styles, "xf"),
        {
            "numFmtId": "0",
            "fontId": "1",
            "fillId": "1",
            "borderId": "1",
            "xfId": "0",
            "applyFont": "1",
            "applyFill": "1",
            "applyBorder": "1",
            "applyAlignment": "1",
        },
    )
    ET.SubElement(header_style, _tag(styles, "alignment"), {"vertical": "center", "wrapText": "1"})
    body_style = ET.SubElement(
        cell_xfs,
        _tag(styles, "xf"),
        {
            "numFmtId": "0",
            "fontId": "0",
            "fillId": "0",
            "borderId": "1",
            "xfId": "0",
            "applyBorder": "1",
            "applyAlignment": "1",
        },
    )
    ET.SubElement(body_style, _tag(styles, "alignment"), {"vertical": "top", "wrapText": "1"})
    cell_styles = ET.SubElement(styles, _tag(styles, "cellStyles"), {"count": "1"})
    ET.SubElement(cell_styles, _tag(styles, "cellStyle"), {"name": "Normal", "xfId": "0", "builtinId": "0"})
    return ET.tostring(styles, encoding="utf-8", xml_declaration=True)


def _write_xlsx(rows: list[dict[str, str]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    content_types = ET.Element(f"{{{_CONTENT_TYPES_NS}}}Types")
    ET.SubElement(content_types, f"{{{_CONTENT_TYPES_NS}}}Default", {"Extension": "rels", "ContentType": "application/vnd.openxmlformats-package.relationships+xml"})
    ET.SubElement(content_types, f"{{{_CONTENT_TYPES_NS}}}Default", {"Extension": "xml", "ContentType": "application/xml"})
    ET.SubElement(content_types, f"{{{_CONTENT_TYPES_NS}}}Override", {"PartName": "/xl/workbook.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"})
    ET.SubElement(content_types, f"{{{_CONTENT_TYPES_NS}}}Override", {"PartName": "/xl/worksheets/sheet1.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"})
    ET.SubElement(content_types, f"{{{_CONTENT_TYPES_NS}}}Override", {"PartName": "/xl/styles.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"})

    root_rels = ET.Element(f"{{{_PACKAGE_REL_NS}}}Relationships")
    ET.SubElement(
        root_rels,
        f"{{{_PACKAGE_REL_NS}}}Relationship",
        {
            "Id": "rId1",
            "Type": f"{_OFFICE_REL_NS}/officeDocument",
            "Target": "xl/workbook.xml",
        },
    )
    workbook = ET.Element(f"{{{_MAIN_NS}}}workbook")
    sheets = ET.SubElement(workbook, _tag(workbook, "sheets"))
    ET.SubElement(
        sheets,
        _tag(workbook, "sheet"),
        {"name": "LinkedIn Queue", "sheetId": "1", f"{{{_OFFICE_REL_NS}}}id": "rId1"},
    )
    workbook_rels = ET.Element(f"{{{_PACKAGE_REL_NS}}}Relationships")
    ET.SubElement(
        workbook_rels,
        f"{{{_PACKAGE_REL_NS}}}Relationship",
        {
            "Id": "rId1",
            "Type": f"{_OFFICE_REL_NS}/worksheet",
            "Target": "worksheets/sheet1.xml",
        },
    )
    ET.SubElement(
        workbook_rels,
        f"{{{_PACKAGE_REL_NS}}}Relationship",
        {
            "Id": "rId2",
            "Type": f"{_OFFICE_REL_NS}/styles",
            "Target": "styles.xml",
        },
    )

    with tempfile.NamedTemporaryFile(
        "wb", delete=False, dir=path.parent, suffix=".tmp"
    ) as temporary:
        temporary_path = Path(temporary.name)
    try:
        with ZipFile(temporary_path, "w", compression=ZIP_DEFLATED) as workbook_file:
            workbook_file.writestr("[Content_Types].xml", ET.tostring(content_types, encoding="utf-8", xml_declaration=True))
            workbook_file.writestr("_rels/.rels", ET.tostring(root_rels, encoding="utf-8", xml_declaration=True))
            workbook_file.writestr("xl/workbook.xml", ET.tostring(workbook, encoding="utf-8", xml_declaration=True))
            workbook_file.writestr("xl/_rels/workbook.xml.rels", ET.tostring(workbook_rels, encoding="utf-8", xml_declaration=True))
            workbook_file.writestr("xl/worksheets/sheet1.xml", _worksheet_xml(rows))
            workbook_file.writestr("xl/styles.xml", _styles_xml())
        temporary_path.replace(path)
    except BaseException:
        temporary_path.unlink(missing_ok=True)
        raise
