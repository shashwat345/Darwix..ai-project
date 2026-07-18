"""
Q2 - End-to-end pipeline: extract -> clean -> chunk -> dedup -> index.
Run: python3 run_pipeline.py
Produces kb/records.json (final structured chunks) and kb/index.json (TF-IDF index).
"""
import json
import sys
from pathlib import Path

THIS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(THIS_DIR / "pipeline"))
sys.path.insert(0, str(THIS_DIR.parent / "common"))

from extract import load_raw_documents
from clean import clean_document, detect_pii, near_duplicate
from chunk import chunk_document
from tfidf import TfidfIndex

KB_DIR = THIS_DIR / "kb"
KB_DIR.mkdir(exist_ok=True)


def run():
    stats = {"docs_in": 0, "extraction_failures": 0, "chunks_before_dedup": 0,
             "duplicate_paragraphs_removed": 0, "pii_flagged_docs": 0, "chunks_final": 0}

    docs = load_raw_documents()
    stats["docs_in"] = len(docs)

    seen_paragraphs = []
    removed_log = []
    all_chunks = []

    for doc in docs:
        if not doc["extraction_ok"]:
            stats["extraction_failures"] += 1
            print(f"[EXTRACTION FAILURE] {doc['filename']}: {doc['extraction_error']}")
            continue

        cleaned_text, report = clean_document(doc)
        pii_flagged = any("pii" in a for a in report["actions"])
        if pii_flagged:
            stats["pii_flagged_docs"] += 1
        print(f"[CLEANED] {doc['filename']}: {report['actions']}")

        if doc["source_type"] == "faq_table":
            kept_text = cleaned_text
        else:
            paragraphs = [p.strip() for p in cleaned_text.split("\n\n") if p.strip()]
            kept_paragraphs = []
            for para in paragraphs:
                dup_of = None
                for seen_text, seen_file in seen_paragraphs:
                    if near_duplicate(para, seen_text, threshold=0.8):
                        dup_of = seen_file
                        break
                if dup_of:
                    removed_log.append({"removed_from": doc["filename"], "duplicate_of_source": dup_of,
                                         "text_preview": para[:60]})
                else:
                    kept_paragraphs.append(para)
                    seen_paragraphs.append((para, doc["filename"]))
            kept_text = "\n\n".join(kept_paragraphs)

        doc_chunks = chunk_document(doc["filename"], kept_text, doc["source_type"], pii_flagged)
        all_chunks.extend(doc_chunks)

    stats["chunks_before_dedup"] = len(all_chunks) + len(removed_log)
    stats["duplicate_paragraphs_removed"] = len(removed_log)
    deduped = all_chunks
    stats["chunks_final"] = len(deduped)

    (KB_DIR / "records.json").write_text(json.dumps(deduped, indent=2))
    (KB_DIR / "dedup_log.json").write_text(json.dumps(removed_log, indent=2))

    index = TfidfIndex().build(deduped)
    index.save(KB_DIR / "index.json")

    (KB_DIR / "pipeline_stats.json").write_text(json.dumps(stats, indent=2))

    print("\n=== PIPELINE STATS ===")
    for k, v in stats.items():
        print(f"{k}: {v}")
    print(f"\nRemoved as near-duplicates: {removed_log}")
    print(f"\nSaved {len(deduped)} chunks to {KB_DIR / 'records.json'}")
    print(f"Saved TF-IDF index to {KB_DIR / 'index.json'}")


if __name__ == "__main__":
    run()
