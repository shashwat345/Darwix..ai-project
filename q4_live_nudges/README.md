# Q4 — Live Insights and Nudges From Call Audio

## How to run
```bash
python3 run_demo.py
```
Regenerates `demo_run_log.json`, `latency_report.md`, and
`false_positive_analysis.md` from a live run (prints nudges to the console —
the CLI **is** the dashboard here, one of the delivery mechanisms the brief
explicitly allows).

## Pipeline
`stream_simulator.py` (replays each scripted call's chunks at compressed-real-time
pace) → `asr_stub.py` (simulated per-chunk ASR delay, see honesty note in that file)
→ `signal_detector.py` (rule-based signal extraction: cross-sell, compliance,
sentiment, payment difficulty, callback, buying signal) → `nudge_engine.py`
(confidence threshold, cooldown, topic grouping, priority, expiry) → console delivery.

## Required test coverage — all 4 scenarios implemented and run
| Scenario file | Covers |
|---|---|
| `1_missed_cross_sell.json` | Missed cross-sell opportunity (customer mentions a motorcycle; agent doesn't pick up on it) |
| `2_compliance_gap.json` | Skipped disclosure (agent quotes a premium with no required disclosure phrase) |
| `3_rising_frustration.json` | Rising frustration (3 escalating frustration mentions; only the first triggers a nudge — cooldown/topic-active suppression verified working) |
| `4_noisy_ambiguous.json` | Noisy/ambiguous call: a customer line surface-matches the cross-sell pattern ("another car") but is negated ("...sold it last year") — **zero nudges fire**, verifying the false-positive guard |

## Latency — see `latency_report.md` (generated from the real run)
P50 end-to-end ≈ 134ms, P95 ≈ 173ms, all dominated by the documented simulated
ASR delay; the actual signal-extraction/nudge-generation/delivery code in this
repo runs in well under 1ms per chunk (genuinely measured, not simulated).

## False-positive analysis — see `false_positive_analysis.md` (generated from the real run)
4/4 fired nudges were true positives across the 4 scenarios (0% FP rate on this test
set); scenario 4 is the deliberate stress test proving the negation guard works, not
just a scenario where nothing happened to match.

## Nudge control implemented
Confidence threshold (0.5), cooldown (8s call-clock), topic grouping (one active
nudge per topic), priority ordering (compliance > payment > frustration > cross-sell/
callback > buying signal), and expiry (15s) — see `nudge_engine.py`. All suppression
decisions (not just fired nudges) are logged in `demo_run_log.json` under `all_events`
for auditability.

## Limitations (also noted inline in latency_report.md)
- Rule-based signal detection: fast and explainable, but recall is bounded by the
  keyword/regex patterns written — a paraphrase like "I've got a Harley too" would
  miss the cross-sell pattern as written. `common/llm_client.py` documents the LLM
  upgrade path for more robust signal extraction, at the cost of added latency and a
  required API key.
- No real audio/ASR was available in this environment — ASR latency and word-error-
  rate under noisy audio are documented as expected behavior, not measured (see
  `asr_stub.py` and the Notes section of `latency_report.md`).
- At 10x scale, this pipeline's own logic is not the bottleneck (sub-ms, pure CPU);
  ASR provider concurrency/quota and network egress would be.
