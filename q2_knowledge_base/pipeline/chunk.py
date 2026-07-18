"""
Q2 - Chunking strategy + metadata schema.

Strategy: paragraph-aware chunking with a bullet-list special case.
  1. Split cleaned text on blank lines into paragraphs.
  2. If a paragraph is a bullet list (3+ lines starting with "- "), split
     it into one chunk PER BULLET, each prefixed with the paragraph's
     heading line for context. Rules/eligibility documents are almost
     always bullet lists where each bullet is an independently citable
     fact (e.g. one age-eligibility rule) -- packing them together dilutes
     TF-IDF term weight for the specific rule a query is about (verified:
     without this split, a query mentioning "cancer" failed to retrieve
     the eligibility bullet that mentions cancer, because it was buried
     inside one large 130-word chunk).
  3. Otherwise, greedily pack paragraphs into ~70-word chunks so one
     product/policy clause/FAQ stays mostly intact for voice read-back.

Each chunk carries the metadata fields required by the schema:
record_id, title, category, source, version, pii, chunk_id.
"""
import re

TARGET_WORDS = 70
BULLET_MIN_COUNT = 3


CATEGORY_BY_FILE = {
    "website_dump_home.txt": "company_overview",
    "website_dump_products.txt": "product",
    "duplicate_marketing_copy.txt": "product",
    "policy_wordings_pdf_extract.txt": "policy",
    "qualification_rules.txt": "qualification",
    "faq_table.csv": "faq",
    "objection_handling.txt": "objection",
    "customer_form_with_pii.txt": "customer_data",
}

TITLE_BY_FILE = {
    "website_dump_home.txt": "SecureLife - Company Overview",
    "website_dump_products.txt": "SecureLife Health Insurance Plans",
    "duplicate_marketing_copy.txt": "SecureLife Health Insurance Plans (Partner Mirror)",
    "policy_wordings_pdf_extract.txt": "SecureLife Policy Wordings v3.2",
    "qualification_rules.txt": "Lead Qualification & Eligibility Rules",
    "faq_table.csv": "Frequently Asked Questions",
    "objection_handling.txt": "Objection Handling Guide",
    "customer_form_with_pii.txt": "Sample Lead Capture Form",
}


def _merge_wrapped_lines(lines):
    """Join a wrapped continuation line (doesn't start with '- ') onto the
    previous bullet line, since raw text sources wrap bullets across
    physical lines (e.g. 'critical illness (cancer, kidney failure, heart\n  surgery...')."""
    merged = []
    for ln in lines:
        stripped = ln.strip()
        if not stripped:
            continue
        if stripped.startswith("- ") or not merged:
            merged.append(stripped)
        else:
            merged[-1] = merged[-1] + " " + stripped
    return merged


def _split_bullets(paragraph: str):
    raw_lines = paragraph.split("\n")
    lines = _merge_wrapped_lines(raw_lines)
    bullet_lines = [ln for ln in lines if ln.startswith("- ")]
    if len(bullet_lines) < BULLET_MIN_COUNT:
        return None  # not a bullet-list paragraph
    heading_lines = [ln for ln in lines if not ln.startswith("- ")]
    heading = heading_lines[0] if heading_lines else ""
    out = []
    for ln in bullet_lines:
        text = f"{heading}\n{ln}" if heading else ln
        out.append(text)
    return out


def _pack_paragraphs(paragraphs, target_words=TARGET_WORDS):
    chunks, current, current_words = [], [], 0
    for para in paragraphs:
        words = len(para.split())
        if current and current_words + words > target_words:
            chunks.append("\n".join(current))
            current, current_words = [], 0
        current.append(para)
        current_words += words
    if current:
        chunks.append("\n".join(current))
    return chunks


def chunk_document(filename: str, cleaned_text: str, source_type: str, pii_flagged: bool, version="1.0"):
    """Returns list of chunk dicts ready for indexing."""
    record_base = filename.rsplit(".", 1)[0]
    category = CATEGORY_BY_FILE.get(filename, "misc")
    title = TITLE_BY_FILE.get(filename, filename)

    chunks_out = []

    if source_type == "faq_table":
        from clean import parse_faq_csv
        for i, (q, a) in enumerate(parse_faq_csv(cleaned_text)):
            chunks_out.append({
                "record_id": f"kb_{record_base}_{i:03d}",
                "chunk_id": f"kb_{record_base}_{i:03d}_c0",
                "title": f"FAQ: {q}",
                "text": f"Q: {q}\nA: {a}",
                "category": category,
                "source": f"{filename} / faq row {i}",
                "version": version,
                "pii": False,
            })
        return chunks_out

    paragraphs = [p.strip() for p in cleaned_text.split("\n\n") if p.strip()]
    if not paragraphs:
        paragraphs = [cleaned_text.strip()] if cleaned_text.strip() else []

    # expand bullet-list paragraphs into individual bullet units before packing
    expanded = []
    for para in paragraphs:
        bullets = _split_bullets(para)
        if bullets:
            expanded.extend(bullets)
        elif para.count("Objection:") >= 2:
            # objection_handling.txt: one paragraph can hold several
            # Objection/Response pairs after nav-noise removal collapsed
            # blank lines; split so each objection is its own retrievable
            # (and citable) unit instead of several being packed together.
            parts = re.split(r"(?=Objection:)", para)
            expanded.extend([p.strip() for p in parts if p.strip()])
        else:
            expanded.append(para)

    packed = _pack_paragraphs(expanded)

    for i, chunk_text in enumerate(packed):
        chunks_out.append({
            "record_id": f"kb_{record_base}_{i:03d}",
            "chunk_id": f"kb_{record_base}_{i:03d}_c0",
            "title": title,
            "text": chunk_text,
            "category": category,
            "source": f"{filename} (section {i+1}/{len(packed)})",
            "version": version,
            "pii": pii_flagged,
        })
    return chunks_out
