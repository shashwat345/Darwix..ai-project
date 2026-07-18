# Q2 — Knowledge-Base Design

## Document schema (per chunk/record)

| Field | Type | Example |
|---|---|---|
| `record_id` | string | `kb_qualification_rules_002` |
| `chunk_id` | string | `kb_qualification_rules_002_c0` (record may have >1 chunk in general; here 1:1) |
| `title` | string | "Lead Qualification & Eligibility Rules" |
| `text` | string | chunk content |
| `category` | enum | `product` / `policy` / `qualification` / `faq` / `objection` / `company_overview` / `customer_data` |
| `source` | string | `qualification_rules.txt (section 3/4)` — doubles as the citation |
| `version` | string | `1.0` |
| `pii` | bool | `true` only for `customer_data` chunks, after redaction |

Sample record (matches the PDF's field-example format):

```json
{
  "record_id": "kb_website_dump_products_001",
  "title": "SecureLife Health Insurance Plans",
  "content": "SecureLife Advantage Plan ... premium starts from Rs 11,200/year.",
  "category": "product",
  "source": "website_dump_products.txt (section 2/3)",
  "version": "1.0",
  "pii": false
}
```

## Chunking strategy
Paragraph-aware packing to ~70 words/chunk, with a bullet-list special case: any
paragraph that is a bulleted rule list is split one-bullet-per-chunk (each bullet
re-prefixed with its section heading) rather than packed together — bullets are
independently-citable facts (e.g. one age-eligibility rule), and packing them diluted
retrieval for rare but important terms (verified: a "cancer" eligibility bullet was
unretrievable until this split was added — see `retrieval_tests.md` #6 for the residual
failure mode even after this fix). See `pipeline/chunk.py` docstring for full rationale.

## Taxonomy & source tracking
Category taxonomy: `company_overview, product, policy, qualification, faq, objection,
customer_data`. Every chunk's `source` field is `<raw filename> (section i/n)` or
`<file> / faq row i`, so every answer is traceable back to one raw input file —
this is the citation shown to the caller and read out by the voice agent
("...per our policy document, section 2/3").

## Versioning
`version` is a per-document string (`1.0`); a real deployment would bump this on any
edit to `data/raw/*` and re-run `run_pipeline.py`, keeping old versions queryable for
audit (not implemented here — flat overwrite — see limitations).

## Embedding / indexing / retrieval / ranking
`common/tfidf.py` implements TF-IDF vectorization + cosine similarity, no external
dependencies or API keys. This is a conscious simplification: it is fully offline,
instant, and 100% explainable, at the cost of being purely lexical (no synonym/
paraphrase understanding — see `retrieval_tests.md` #6). The single seam
`TfidfIndex.query(text, top_k)` is where a production embedding index (OpenAI/Cohere
embeddings + FAISS/Pinecone) would be swapped in without touching any caller
(`q1_voice_agent/agent.py`, `serve.py`).

Ranking = cosine similarity of TF-IDF vectors, top-k with a `min_score` floor
(0.05 by default) below which nothing is returned — this floor is what powers the
voice agent's "I don't have that information" fallback.

## PII handling
`pipeline/clean.py::detect_pii` flags email/phone/PAN/Aadhaar/DOB patterns via regex.
Any document classified `source_type="form"` (customer-submitted data) is redacted in
place (`redact_pii`) before it ever reaches chunking/indexing — see
`data/raw/customer_form_with_pii.txt` vs. the redacted version indexed. Marketing/policy
docs are only flagged, not redacted, since they aren't expected to contain PII (and if
they unexpectedly do, `pipeline_stats.json` surfaces `pii_flagged_docs` for a human to
review).

## Connection to Q1 / retrieval interface
`serve.py` exposes the same `retrieve()` function over a tiny stdlib HTTP endpoint
(`POST /retrieve {"query": "...", "top_k": 3}`) so the voice agent process (Q1) queries
the KB exactly as a real microservice would, instead of importing the module directly —
this is the "working connection between the knowledge base and the voice agent" the
brief calls out explicitly.
