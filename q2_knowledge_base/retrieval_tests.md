# Q2 — Retrieval Testing (actual output from `pipeline/retrieve.py` against `kb/index.json`)

Six queries were run (one more than the required five) to cover product, policy,
qualification, FAQ, objection, and one deliberately hard edge case. All results below
are the real output of the pipeline, not hand-written.

---

### 1. "how much is the premium for the advantage plan" — **product**
- **Retrieved (top-1):** `kb_website_dump_products_001_c0`, score 0.308
  Text: "SecureLife Advantage Plan ... premium for this plan starts from Rs 11,200 per year..."
  Source: `website_dump_products.txt (section 2/3)`
- **Relevance:** Directly answers the question with the exact figure and plan name.
- **Verdict: Correct**

### 2. "what is the waiting period for pre-existing diseases" — **policy**
- **Retrieved (top-1):** `kb_website_dump_home_001_c0`, score 0.341 — marketing bullet
  "Cover for pre-existing diseases after waiting period" (source: website home page).
- **Retrieved (top-2):** `kb_policy_wordings_pdf_extract_001_c0`, score 0.300 — clause 4.2,
  the authoritative policy text ("36-month waiting period... Senior Citizen plan reduces
  this to 24 months").
- **Relevance:** Both chunks are on-topic; the marketing bullet is thinner and less
  precise (no numbers) than the actual policy clause, which is ranked #2 instead of #1.
- **Verdict: Partially correct** — a production system should boost `category=policy`
  over `category=company_overview` for this kind of question (see Limitations).

### 3. "am I eligible if I am 70 years old" — **qualification**
- **Retrieved (top-1):** `kb_qualification_rules_000_c0`, score 0.219 — contains the
  18–65 / 61–75 / 75+ age-band rules.
  Source: `qualification_rules.txt (section 1/4)`
- **Relevance:** Contains the exact rule that answers the question (70 falls in the
  61–75 Senior Citizen band).
- **Verdict: Correct**

### 4. "is COVID-19 treatment covered" — **FAQ**
- **Retrieved (top-1):** `kb_faq_table_001_c0`, score 0.700
  Text: "Q: Is COVID-19 treatment covered? A: Yes, COVID-19 hospitalization is covered..."
  Source: `faq_table.csv / faq row 1`
- **Relevance:** Near-exact lexical match to the FAQ question; highest score of all
  six tests.
- **Verdict: Correct**

### 5. "your price is too high compared to other companies" — **objection**
- **Retrieved (top-1):** `kb_objection_handling_000_c0`, score 0.410
  Text: 'Objection: "Your premium is too high compared to other companies." Response:
  Acknowledge the concern...'
- **Relevance:** Matches the exact objection pattern the guide was written for.
- **Verdict: Correct**

### 6. "do you cover cancer treatment happening right now" — **stress test / edge case**
- **Retrieved (top-1):** `kb_faq_table_002_c0`, score 0.201 — maternity-cover FAQ (wrong).
- **The actually-relevant chunk** (`kb_qualification_rules_002_c0`, "critical illness
  (cancer, kidney failure...) requires medical underwriting") scored only **0.084** and
  did **not** make the top-3.
- **Relevance:** Wrong record surfaced as top result.
- **Verdict: Incorrect** — this is a genuine, reproduced failure of the TF-IDF/lexical
  retriever: it over-weights the shared word "cover"/"covers" against the maternity FAQ
  and under-weights "cancer" because it appears once in a longer eligibility bullet.
  **This is exactly the case the voice agent's grounded-fallback must catch**: since no
  chunk clears a reasonable confidence bar for this specific claim, the agent should say
  "I don't have a confirmed answer on that — let me get a specialist to call you back,"
  not read out the maternity answer. See `q1_voice_agent/agent.py`
  (`UNSUPPORTED_SCORE_THRESHOLD`) for how this is enforced, and
  `LIMITATIONS_AND_PRODUCTION_PLAN.md` for the semantic-embedding fix.

---

## Summary

| # | Query type | Verdict |
|---|---|---|
| 1 | Product | Correct |
| 2 | Policy | Partially correct |
| 3 | Qualification | Correct |
| 4 | FAQ | Correct |
| 5 | Objection | Correct |
| 6 | Edge case (critical illness) | Incorrect — caught by fallback threshold |

4/6 correct, 1/6 partially correct, 1/6 incorrect-but-safely-caught. Raw JSON output
backing this table is in `retrieval_tests_raw.json` (regenerate with
`python3 pipeline/retrieve.py "<query>"`).
