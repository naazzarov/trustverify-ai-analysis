import argparse
from io import BytesIO
import posixpath
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import xml.etree.ElementTree as ET

CORE = "http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
DC = "http://purl.org/dc/elements/1.1/"
PRESENTATION = "http://schemas.openxmlformats.org/presentationml/2006/main"
DRAWING = "http://schemas.openxmlformats.org/drawingml/2006/main"
OFFICE_RELS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
SHEET = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
COVER = "ppt/slides/slide1.xml"
AUTHOR = "BAHODIR KODIRJON UGLI NAZAROV"

for prefix, namespace in [("cp", CORE), ("dc", DC), ("p", PRESENTATION), ("a", DRAWING), ("r", OFFICE_RELS), ("x", SHEET)]:
    ET.register_namespace(prefix, namespace)


def core_properties(data):
    tree = ET.fromstring(data)
    fields = [
        (DC, "creator", AUTHOR),
        (CORE, "lastModifiedBy", AUTHOR),
        (DC, "title", "TrustVerify: Executable Verification of AI-Generated Data Analysis"),
    ]
    for namespace, tag, value in fields:
        qualified = f"{{{namespace}}}{tag}"
        element = tree.find(qualified)
        if element is None:
            element = ET.SubElement(tree, qualified)
        element.text = value
    return ET.tostring(tree, encoding="utf-8", xml_declaration=True)


def cover_duotone(source, logo, ink, background):
    rels = ET.fromstring(source.read("ppt/slides/_rels/slide1.xml.rels"))
    matching_ids = set()
    for rel in rels:
        if rel.attrib["Type"].endswith("/image"):
            target = rel.attrib["Target"]
            name = target.lstrip("/") if target.startswith("/") else posixpath.normpath(
                posixpath.join(posixpath.dirname(COVER), target)
            )
            if source.read(name) == logo:
                matching_ids.add(rel.attrib["Id"])

    tree = ET.fromstring(source.read(COVER))
    pictures = tree.findall(f".//{{{PRESENTATION}}}pic/{{{PRESENTATION}}}blipFill/{{{DRAWING}}}blip")
    matches = [picture for picture in pictures if picture.get(f"{{{OFFICE_RELS}}}embed") in matching_ids]
    if len(matches) != 1:
        raise ValueError(f"Expected one cover wordmark, found {len(matches)}")

    # Map the original black strokes and white field to ink and the cover background.
    effect = ET.Element(f"{{{DRAWING}}}duotone")
    ET.SubElement(effect, f"{{{DRAWING}}}srgbClr", val=ink)
    ET.SubElement(effect, f"{{{DRAWING}}}srgbClr", val=background)
    matches[0].insert(0, effect)
    return ET.tostring(tree, encoding="utf-8", xml_declaration=True)


def annotate_workbook(data, category, citation, font):
    q = lambda name: f"{{{SHEET}}}{name}"

    def inline_text(row, cell_ref, text):
        cell = ET.Element(q("c"), r=cell_ref, t="inlineStr")
        ET.SubElement(ET.SubElement(cell, q("is")), q("t")).text = text
        row.insert(0, cell)

    output = BytesIO()
    with ZipFile(BytesIO(data)) as book, ZipFile(output, "w", ZIP_DEFLATED) as annotated:
        for name in book.namelist():
            part = book.read(name)
            if name == "xl/worksheets/sheet1.xml":
                tree = ET.fromstring(part)
                rows = tree.find(q("sheetData"))
                header = rows.find(q("row"))
                if any(cell.get("r") == "A1" for cell in header):
                    raise ValueError("Unexpected category field in chart workbook")
                inline_text(header, "A1", category)
                source_row = str(max(int(row.attrib["r"]) for row in rows) + 2)
                inline_text(ET.SubElement(rows, q("row"), r=source_row), f"A{source_row}", f"Source: {citation}")
                part = ET.tostring(tree, encoding="utf-8", xml_declaration=True)
            elif name == "xl/styles.xml":
                tree = ET.fromstring(part)
                style = tree.find(f"{q('fonts')}/{q('font')}")
                family = style.find(q("name"))
                if family is None:
                    family = ET.SubElement(style, q("name"))
                family.set("val", font)
                part = ET.tostring(tree, encoding="utf-8", xml_declaration=True)
            annotated.writestr(name, part)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("presentation", type=Path)
    parser.add_argument("wordmark", type=Path)
    parser.add_argument("ink")
    parser.add_argument("background")
    parser.add_argument("--chart-font")
    parser.add_argument("--chart-source", nargs=2, action="append", default=[])
    args = parser.parse_args()
    temporary = args.presentation.with_suffix(".styled.pptx")
    with ZipFile(args.presentation) as source, ZipFile(temporary, "w", ZIP_DEFLATED) as destination:
        candidates = [name for name in source.namelist() if name.startswith("ppt/slides/charts/embeddings/") and name.endswith(".xlsx")]
        if args.chart_source and len(candidates) != len(args.chart_source):
            raise ValueError("Each editable chart must have a workbook source note")
        workbook_notes = dict(zip(candidates, args.chart_source))
        for name in source.namelist():
            if name == "docProps/core.xml":
                data = core_properties(source.read(name))
            elif name == COVER:
                data = cover_duotone(source, args.wordmark.read_bytes(), args.ink, args.background)
            else:
                data = source.read(name)
                if name in workbook_notes:
                    data = annotate_workbook(data, *workbook_notes[name], args.chart_font)
            destination.writestr(name, data)
    temporary.replace(args.presentation)


if __name__ == "__main__":
    main()
