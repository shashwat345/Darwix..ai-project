# Q4 — Latency Report (measured from the real run in `demo_run_log.json`)

Total chunks processed across 4 scenarios: 28

| Component | P50 (ms) | P95 (ms) | Max (ms) |
|---|---|---|---|
| asr | 113.86 | 170.69 | 177.74 |
| signal_extraction | 0.1 | 0.21 | 0.29 |
| nudge_generation | 0.01 | 0.05 | 0.07 |
| delivery | 0.0 | 0.28 | 1.29 |
| end_to_end | 113.95 | 170.74 | 177.89 |

## Notes
- `asr` latency is a documented simulated delay (50-180ms band, see `asr_stub.py`) standing in for a real streaming ASR call — not measured against real audio.
- `signal_extraction`, `nudge_generation`, and `delivery` are genuinely measured wall-clock time for the actual rule-based Python code in this repo (sub-millisecond, as expected for regex/dict operations with no network or model call).
- `end_to_end` = audio received -> transcription -> signal detection -> nudge generation -> console delivery, all within the same chunk-processing step (no cross-chunk queuing here).
- **At 10x call volume**: the rule-based stages would scale roughly linearly with negligible risk (pure CPU, no I/O); the real bottleneck at scale is the ASR provider's concurrent-stream quota and network latency, not this repo's logic.
- **With noisy audio**: ASR word-error-rate would rise (not modeled here — this stub always returns the scripted text verbatim), which would directly degrade signal-detector recall/precision since it is keyword-based; a production system would need ASR confidence scores threaded into `detect_signals` to suppress low-confidence words rather than trusting every transcribed token.