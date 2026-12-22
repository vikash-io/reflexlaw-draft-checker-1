"""Local-only draft ingestion and JSON command."""

import argparse
import json
import sys
from pathlib import Path
from zipfile import ZipFile

from .prose import reflow
from .engine import DOCUMENT_TYPES, evaluate


def read_document(path):
    if path.stat().st_size > 25 * 1024**2:
        raise ValueError("File exceeds 25 MiB")
    suffix = path.suffix.lower()
    warnings, blocks = [], []
    if suffix == ".txt":
        blocks.append(("text", path.read_text(encoding="utf-8-sig")))
    elif suffix == ".pdf":
        from pypdf import PdfReader

        pdf = PdfReader(path)
        if pdf.is_encrypted or len(pdf.pages) > 500:
            raise ValueError("Encrypted PDF or more than 500 pages")
        for i, page in enumerate(pdf.pages, 1):
            body = page.extract_text() or ""
            resources = page.get("/Resources") or {}
            if resources:
                resources = resources.get_object()
            objects = resources.get("/XObject")
            has_image = objects and any(
                obj.get_object().get("/Subtype") in ("/Image", "/Form")
                for obj in objects.get_object().values()
            )
            if has_image or (not body.strip() and page.get_contents()):
                from .ocr import scan

                try:
                    scanned = scan(path, i)
                except Exception as error:
                    warnings.append(
                        f"Page {i} OCR failed ({type(error).__name__}). Inspect original."
                    )
                else:
                    if not scanned.strip() and has_image and body.strip():
                        warnings.append(
                            f"Page {i} image text could not be confirmed. Inspect original."
                        )
                    if scanned.strip():
                        # A raster already contains visible headers and footers.
                        if len(scanned.strip()) > len(body.strip()):
                            body = scanned
                            warnings.append(
                                f"Page {i} used OCR. Verify the recognised content."
                            )
                        else:
                            warnings.append(
                                f"Page {i} includes graphics. Inspect them for missed text."
                            )
            if not body.strip():
                warnings.append(f"Page {i} has no readable text.")
            blocks.append((f"page {i}", body))
    elif suffix == ".docx":
        from docx import Document
        from docx.text.paragraph import Paragraph

        with ZipFile(path) as archive:
            if sum(x.file_size for x in archive.infolist()) > 100 * 1024**2:
                raise ValueError("DOCX expansion exceeds 100 MiB")
            if any(
                n.startswith(("word/footnotes", "word/endnotes"))
                for n in archive.namelist()
            ):
                warnings.append("Check footnotes and endnotes separately.")
        doc = Document(path)

        def collect(container, prefix):
            for i, part in enumerate(container.iter_inner_content(), 1):
                if isinstance(part, Paragraph):
                    blocks.append((f"{prefix} paragraph {i}", part.text))
                else:
                    seen = set()
                    for j, row in enumerate(part.rows, 1):
                        for k, cell in enumerate(row.cells, 1):
                            if cell._tc not in seen:
                                seen.add(cell._tc)
                                collect(cell, f"{prefix} table {i} row {j} cell {k}")

        collect(doc, "body")
        for i, section in enumerate(doc.sections, 1):
            for name in (
                "header",
                "footer",
                "first_page_header",
                "first_page_footer",
                "even_page_header",
                "even_page_footer",
            ):
                part = getattr(section, name)
                if not part.is_linked_to_previous:
                    collect(part, f"section {i} {name}")
    else:
        raise ValueError("Expected .txt, .pdf or .docx")
    text = "\n".join(body for _, body in blocks)
    if not text.strip() or "\x00" in text:
        raise ValueError("No usable text. Supply readable text or OCR first.")
    locations = []
    for label, body in blocks:
        locations.extend([label] * (body.count("\n") + 1))
    return text, locations, warnings


def main():
    class Parser(argparse.ArgumentParser):
        def error(self, message):
            self.exit(2, json.dumps({"error": message}) + "\n")

    parser = Parser(prog="check")
    parser.add_argument(
        "--type",
        required=True,
        choices=sorted(DOCUMENT_TYPES),
    )
    parser.add_argument("--draft", type=Path, required=True)
    parser.add_argument("--facts", type=Path)
    args = parser.parse_args()
    try:
        text, locations, warnings = read_document(args.draft)
        facts = None
        if args.facts:
            facts, fact_locations, issues = read_document(args.facts)
            facts = reflow(facts, fact_locations)
            warnings.extend("Facts: " + issue for issue in issues)
        result = evaluate(args.type, text, facts, locations, warnings)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except Exception as exc:
        print(json.dumps({"error": str(exc) or type(exc).__name__}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
