# Q3 — ASR/TTS Configuration & Test Report

**Important scope note:** this sandbox has no telephony account, microphone/speaker
hardware access, or real Filipino/Indonesian speech audio to test against (agreed with
the requester up front). What follows is (a) the concrete production configuration this
prototype is built to plug into, and (b) what was actually validated here: the
localization/dialogue logic in `ph_bot.py`/`id_bot.py`, driven by text that stands in
for ASR output. This distinction is called out explicitly per the assessment's own
"likely rejection conditions" (no unmeasured/undemonstrated claims).

## Planned production ASR/TTS configuration

| Market | ASR provider/model | Languages/locale | TTS voice |
|---|---|---|---|
| Philippines | Google Cloud Speech-to-Text (`fil-PH`, `en-PH` fallback) or Deepgram Nova-2 multilingual | Filipino/Tagalog + English, code-switching enabled via multi-locale hints | Google Cloud TTS `fil-PH-Wavenet` (neural Filipino voice); no true Taglish-native TTS voice exists commercially as of this writing — **documented compromise**: synthesize the Taglish script through the Filipino voice, accepting an English-accented pronunciation of embedded English terms (e.g. "bancassurance," "rider") |
| Indonesia | Google Cloud Speech-to-Text (`id-ID`) or Deepgram Nova-2, tested against standard Jakarta-accented and Medan-accented sample audio | Formal + colloquial Bahasa, finance loanwords | Google Cloud TTS `id-ID-Wavenet` (neural Indonesian voice) — no commercially available regional-accent TTS voice; **documented compromise**: agent speaks in standard Indonesian TTS regardless of the customer's regional accent (asymmetric — bot understands accented input via ASR, but always replies in standard-accent TTS) |

## Code-switching behavior (expected, to be validated against real audio)
Both Google STT and Deepgram support multi-language hints per request; in practice
code-switching mid-sentence (e.g. "sige po, i-adjust natin yung coverage") is the
hardest case for any ASR — expect higher word-error-rate on the English-embedded
segments than on pure-Tagalog/Bahasa segments. This is a known, documented limitation
of current commercial ASR for Southeast Asian code-switched speech, not something this
prototype claims to have solved.

## Regional accent (Indonesia)
`id_call_1_cooperative_colloquial_accent` in `transcripts/` tags customer turns with an
`accent_note` field (e.g. "Medan-accented Indonesian: harder consonants, 'kan' particle
usage") to represent what a production system would receive as ASR metadata/confidence
alongside the transcript. The dialogue logic itself is accent-agnostic (it only sees
text), so the actual accent-robustness question is entirely an ASR-model question,
answered by which provider/model is chosen and how it's tuned — not by this bot's
dialogue code.

## What was actually tested here
- Intent/slot extraction against colloquial and code-switched **text** inputs (see
  `ph_bot.py`/`id_bot.py` regex patterns and `transcripts/*.md`).
- Fallback/escalation staying in-language (no unexpected English switching) — verified:
  every agent line in all 4 transcripts remains in Taglish or Bahasa respectively, including
  the escalation lines.
- Localization vs. literal translation — see `localization_examples.md`.

## Known native-speaker / compliance gaps
- No native Filipino/Indonesian speaker reviewed these scripts for regional idiom
  accuracy, insurance/finance-industry compliance language, or unintentionally
  offensive phrasing — required before any real deployment.
- Real regulatory disclosure requirements for Philippine insurance calls (IC circulars)
  and Indonesian multifinance collections calls (OJK POJK rules on collection conduct/
  hours/tone) are not implemented; the objection/collections scripts here are
  illustrative, not compliance-reviewed.
- No real accented audio was tested; the "regional accent performance" claim in the
  assessment brief cannot be honestly reported as measured — only planned.
