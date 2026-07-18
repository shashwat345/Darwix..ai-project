# Q3 — Results Summary

## How to run
```bash
python3 run_test_calls.py   # regenerates transcripts/*.md from scratch
```

## Test coverage across the 4 calls (2 per market)

| Call | Required coverage hit |
|---|---|
| `ph_call_1_cooperative_taglish` | Cooperative customer, natural Taglish/code-switching |
| `ph_call_2_objection_escalation` | Sector-specific objection (premium too high), human escalation |
| `id_call_1_cooperative_colloquial_accent` | Cooperative, colloquial Bahasa, Indonesian regional-accent note |
| `id_call_2_objection_terms_escalation` | Objection mixing finance loanwords (denda/tenor/DP), human escalation |

All 6 required test-coverage items (cooperative, sector objection, mixed English/finance
terms, colloquial speech, human escalation, Indonesian regional accent) are covered
across these 4 calls.

## Key files
- `ph_bot.py`, `id_bot.py` — dialogue managers (rule-based, same design pattern as Q1's `agent.py`)
- `localization_examples.md` — 3 adaptation-vs-translation examples per market
- `ASR_TTS_CONFIG.md` — planned production ASR/TTS config, and an honest account of
  what is/isn't validated in this text-only prototype
- `transcripts/` — the 4 recorded (text-simulated) calls

## Known limitations (see ASR_TTS_CONFIG.md for full detail)
No real ASR/TTS or native-speaker review was possible in this environment; the
localization and dialogue-flow logic is real and tested, but the ASR-accuracy and
accent-performance claims the assessment asks for are documented as a production plan,
not measured results.
