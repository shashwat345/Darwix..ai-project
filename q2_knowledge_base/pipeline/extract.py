"""
Q2 - Data collection & parsing.

Simulates two source types the assessment calls out:
  1. Website extraction  (HTML-like text dumps with nav/header/footer noise)
  2. Document parsing    (PDF-extracted text with page numbers / repeated
                           headers, broken across pages)

In production, website extraction would use requests+BeautifulSoup /
Playwright (for JS-rendered pages) and document parsing would use
pdfplumber/PyMuPDF. Here the raw/*.txt files already emulate the *output*
of those extractors (including their typical mess), so this module's job
is to load them and tag each with a `source_type` used later by clean.py.
"""
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

SOURCE_TYPES = {
    "website_dump_home.txt": "website",
    "website_dump_products.txt": "website",
    "duplicate_marketing_copy.txt": "website",
    "policy_wordings_pdf_extract.txt": "pdf",
    "qualification_rules.txt": "internal_doc",
    "faq_table.csv": "faq_table",
    "objection_handling.txt": "internal_doc",
    "customer_form_with_pii.txt": "form",
}


def load_raw_documents():
    """Returns list of {filename, source_type, raw_text, extraction_ok, extraction_error}."""
    docs = []
    for fname, source_type in SOURCE_TYPES.items():
        path = RAW_DIR / fname
        extraction_ok = True
        extraction_error = None
        try:
            raw_text = path.read_text(encoding="utf-8")
            if len(raw_text.strip()) == 0:
                extraction_ok = False
                extraction_error = "empty_after_extraction"
        except Exception as e:  # simulates extraction failure handling
            raw_text = ""
            extraction_ok = False
            extraction_error = str(e)

        docs.append({
            "filename": fname,
            "source_type": source_type,
            "raw_text": raw_text,
            "extraction_ok": extraction_ok,
            "extraction_error": extraction_error,
        })
    return docs


if __name__ == "__main__":
    docs = load_raw_documents()
    for d in docs:
        status = "OK" if d["extraction_ok"] else f"FAILED ({d['extraction_error']})"
        print(f"{d['filename']:35s} [{d['source_type']:12s}] {status}")
