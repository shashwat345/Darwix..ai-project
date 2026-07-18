# AI Engineer Assessment — Submission

Health-insurance lead qualification, built end to end across all four questions.
Every pipeline runs standalone with **zero external API keys** (Python 3.10+
standard library + numpy only) — see `ARCHITECTURE.md` for the full design
rationale and `.env.example` for the optional production upgrades.

## Scope note (agreed with the requester before building)
This was built in a sandboxed environment with no telephony account, no
microphone/speaker hardware, no live call audio, and no native-speaker reviewers
available. Rather than produce paper/architecture-only answers (an explicit
rejection condition in the brief), every question below has **working, executable
code that was actually run** to produce its transcripts/results — but Q1's "web
calling interface" uses the browser's own mic/speaker (not a phone number), and
Q3's calls are text-simulated. Every such substitution is labeled in the relevant
`results_summary.md`/`README.md`/code comments, along with the exact production
swap-in point.

## Layout
```
q2_knowledge_base/   Q2 — data cleaning, chunking, TF-IDF retrieval, 6 test queries with verdicts
q1_voice_agent/      Q1 — dialogue manager grounded in Q2's KB, web calling interface, 5 test calls
q3_multilingual_bots/ Q3 — Philippines (Taglish) + Indonesia (Bahasa) bots, 4 test calls
q4_live_nudges/      Q4 — streaming signal detection + nudge engine, latency + false-positive report
common/              Shared TF-IDF engine + optional LLM hook
```

## Quick start (run everything from scratch)
```bash
pip install -r requirements.txt

cd q2_knowledge_base && python3 run_pipeline.py && cd ..
cd q1_voice_agent && python3 run_test_calls.py && cd ..
cd q3_multilingual_bots && python3 run_test_calls.py && cd ..
cd q4_live_nudges && python3 run_demo.py && cd ..
```
Each produces its own transcripts/reports in place (see per-folder `README.md` /
`results_summary.md` for exact file locations).

To try the Q1 voice agent live in a browser:
```bash
python3 q2_knowledge_base/serve.py &     # KB retrieval service, port 8801
python3 q1_voice_agent/server.py &       # agent backend, port 8802
# open q1_voice_agent/web/index.html in Chrome, click "Start Call"
```

## Per-question index
- **Q1** (`q1_voice_agent/`): `script_and_rules.md` (script/rules), `agent.py`
  (dialogue manager), `transcripts/` (5 required test calls),
  `results_summary.md`.
- **Q2** (`q2_knowledge_base/`): `KB_DESIGN.md` (schema/chunking/taxonomy/
  versioning/retrieval design), `kb/records.json` (structured records),
  `retrieval_tests.md` (6 test queries, verdicts).
- **Q3** (`q3_multilingual_bots/`): `ph_bot.py`, `id_bot.py`,
  `localization_examples.md` (adaptation vs. translation), `ASR_TTS_CONFIG.md`
  (planned production config + honest scope of what's validated here),
  `transcripts/` (4 required test calls).
- **Q4** (`q4_live_nudges/`): `signal_detector.py`, `nudge_engine.py`,
  `latency_report.md` (P50/P95, real measurements), `false_positive_analysis.md`
  (real run, 0% FP on the 4 required scenarios), `README.md`.

## Video walkthrough
No video-recording capability is available in this text/code environment, so a
video was not produced. `ARCHITECTURE.md` plus each question's `results_summary.md`
are written to cover exactly what the brief asks the video to cover (system
overview, design decisions, KB/retrieval design, multilingual handling, live
nudges, error/fallback cases, limitations) — Prashant, happy to walk through any
of it live or turn this into a recorded screen-share if useful.

## Known limitations & production-improvement plan
See `LIMITATIONS_AND_PRODUCTION_PLAN.md`.
