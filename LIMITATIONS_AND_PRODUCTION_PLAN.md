# Known Limitations & Production-Improvement Plan

## Cross-cutting
- **No real telephony, live audio, or native-speaker review** was available in this
  build environment (agreed with the requester up front). Production plan: integrate
  Twilio/Vapi/Retell for Q1's phone number and Q3's markets; commission native
  Filipino/Indonesian speaker + compliance review before any real deployment.
- **Retrieval is lexical (TF-IDF), not semantic.** Verified failure case:
  `q2_knowledge_base/retrieval_tests.md` #6 — a query about cancer coverage
  retrieved the wrong (maternity) FAQ because "cancer" appears only once in a longer
  eligibility bullet. Production plan: swap `common/tfidf.py`'s `TfidfIndex.query()`
  for OpenAI/Cohere embeddings + FAISS/Pinecone — the interface is already the single
  seam for this, no caller changes needed.
- **Dialogue/NLU is rule-based (regex/keywords),** not an LLM. This makes Q1/Q3/Q4
  fast, deterministic, and explainable, but brittle to phrasing outside the written
  patterns. Production plan: `common/llm_client.py` is the documented seam; a real
  deployment would use it for intent classification and response paraphrasing while
  keeping retrieval-grounding as a hard constraint (never let the LLM answer policy
  questions from parametric knowledge).

## Q1 — Voice agent
- Web Speech API (browser mic/TTS) stands in for a real phone number; swap for
  Twilio Voice + a speech-to-text/text-to-speech provider behind the same
  `agent.py`/`server.py` contract (agent.py never touches audio directly, so this is
  a `server.py`-only change).
- Slot extraction (age/phone/name) is regex-based; multi-language or heavily
  accented input would need a real ASR + NLU layer.
- CRM action is a local JSON append (`crm_leads.json`); production would POST to a
  real CRM webhook (Salesforce/HubSpot), same interface, different `create_lead` body.

## Q2 — Knowledge base
- No real versioning/history (flat overwrite on each `run_pipeline.py` run);
  production would keep prior `version` snapshots queryable for audit.
- PII redaction is regex-based (email/phone/PAN/Aadhaar/DOB patterns); production
  would want a dedicated PII-detection library/service for recall guarantees.
- Category-aware ranking boost (e.g., prefer `policy` over `company_overview` for
  policy-sounding questions) is not implemented — see retrieval_tests.md #2.

## Q3 — Multilingual bots
- Entirely text-simulated; no real ASR/TTS was run. See `ASR_TTS_CONFIG.md` for the
  full honest breakdown of what's validated (dialogue/localization logic) vs. planned
  (ASR accuracy, accent performance, TTS voice quality).
- No regulatory/compliance review (Philippine IC circulars, Indonesian OJK collection
  rules) — required before real deployment in either market.

## Q4 — Live nudges
- ASR latency is simulated (see `asr_stub.py`); real streaming ASR word-error-rate
  under noisy audio is not modeled, and would directly degrade the keyword-based
  signal detector's recall/precision (documented mitigation: thread ASR confidence
  scores into `detect_signals` to discount low-confidence tokens).
- At 10x call volume, this repo's own logic (regex/dict operations) is not the
  bottleneck (sub-millisecond, pure CPU); the real constraint would be the ASR
  provider's concurrent-stream quota/cost and the delivery channel's fan-out (a
  WebSocket-per-call or webhook approach would need connection pooling/backpressure
  at that scale, not implemented here).
- Compliance/cross-sell/sentiment detection is keyword-based; a paraphrase outside
  the written patterns (e.g. "I've got a Harley too" instead of "motorcycle") would
  be missed — see the LLM upgrade path above.
