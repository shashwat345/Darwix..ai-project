"""
Q2 - Cleaning: nav/boilerplate removal, PII detection/redaction,
terminology & date standardization, and duplicate/near-duplicate removal.
"""
import re
import csv
import io
import difflib
from datetime import datetime

NAV_LINE_PATTERNS = [
    r"^home \| products \| claims.*$",
    r"^follow us:.*$",
    r"^copyright \d{4}.*$",
    r"^=+$",
    r"^-+$",
    r"^page \d+ of \d+$",
    r"^securelife health insurance - policy wordings v[\d.]+$",
]
NAV_RE = re.compile("|".join(NAV_LINE_PATTERNS), re.IGNORECASE)

# terminology standardization: map inconsistent synonyms -> canonical term
TERMINOLOGY_MAP = {
    r"\binstallment amount\b": "premium",
    r"\bpayment amount\b": "premium",
    r"\bsum insured\b": "sum insured",  # canonical, kept for clarity
}

PII_PATTERNS = {
    "email": re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
    "phone_in": re.compile(r"(\+?91[-\s]?)?\d{5}[-\s]?\d{5}\b"),
    "pan": re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"),
    "aadhaar": re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b"),
    "dob": re.compile(r"\b\d{2}-\d{2}-\d{4}\b"),
}


def remove_nav_noise(text: str) -> str:
    lines = text.split("\n")
    kept = [ln for ln in lines if not NAV_RE.match(ln.strip())]
    # collapse resulting blank-line runs
    out, blank_run = [], 0
    for ln in kept:
        if ln.strip() == "":
            blank_run += 1
            if blank_run > 1:
                continue
        else:
            blank_run = 0
        out.append(ln)
    return "\n".join(out).strip()


def standardize_terminology(text: str) -> str:
    for pattern, canonical in TERMINOLOGY_MAP.items():
        text = re.sub(pattern, canonical, text, flags=re.IGNORECASE)
    return text


def detect_pii(text: str):
    """Returns dict of pii_type -> list of matches found (for flagging, not storage)."""
    found = {}
    for pii_type, pattern in PII_PATTERNS.items():
        matches = pattern.findall(text)
        if matches:
            found[pii_type] = matches
    return found


def redact_pii(text: str) -> str:
    redacted = text
    for pii_type, pattern in PII_PATTERNS.items():
        redacted = pattern.sub(f"[REDACTED_{pii_type.upper()}]", redacted)
    return redacted


def is_probably_garbled(text: str) -> bool:
    """Heuristic extraction-error flag: too high a ratio of non-alnum chars."""
    if not text.strip():
        return True
    alnum = sum(c.isalnum() or c.isspace() for c in text)
    return (alnum / len(text)) < 0.6


def near_duplicate(text_a: str, text_b: str, threshold: float = 0.85) -> bool:
    ratio = difflib.SequenceMatcher(None, text_a, text_b).ratio()
    return ratio >= threshold


def parse_faq_csv(raw_text: str):
    """FAQ table -> list of (question, answer) pairs."""
    reader = csv.DictReader(io.StringIO(raw_text))
    return [(row["question"], row["answer"]) for row in reader]


def clean_document(doc: dict):
    """
    Applies the full cleaning pass to one loaded raw document.
    Returns the cleaned text plus a report of what was done (for traceability).
    """
    report = {"filename": doc["filename"], "actions": []}

    if doc["source_type"] == "faq_table":
        # structured already; just flag any PII in answers
        pii = detect_pii(doc["raw_text"])
        if pii:
            report["actions"].append(f"pii_flagged:{list(pii.keys())}")
        return doc["raw_text"], report

    text = doc["raw_text"]

    if is_probably_garbled(text):
        report["actions"].append("flagged_garbled_extraction")

    if doc["source_type"] in ("website", "pdf"):
        before_len = len(text)
        text = remove_nav_noise(text)
        report["actions"].append(f"nav_noise_removed:{before_len - len(text)}_chars")

    text = standardize_terminology(text)
    report["actions"].append("terminology_standardized")

    pii = detect_pii(text)
    if pii:
        report["actions"].append(f"pii_detected:{list(pii.keys())}")
        if doc["source_type"] == "form":
            text = redact_pii(text)
            report["actions"].append("pii_redacted")

    return text, report
