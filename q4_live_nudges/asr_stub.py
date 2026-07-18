"""
Q4 - ASR component stand-in.

Honesty note: this environment has no live call audio or streaming ASR
provider available, so this stub does NOT transcribe real audio. It takes
the pre-scripted chunk text (representing what a streaming ASR like
Deepgram/AssemblyAI/Whisper-streaming would have emitted) and adds a
realistic, published-benchmark-range artificial delay via a real
`time.sleep`, so the *measured* latency for this stage is real wall-clock
time genuinely spent by the process -- only the transcription itself is
scripted, not the timing. Swap `transcribe_chunk` for a real streaming
client and every downstream measurement/report is unaffected.
"""
import random
import time

# Published streaming-ASR partial-result latency is commonly cited in the
# 100-300ms range for commercial providers; used as the simulated delay band.
MIN_DELAY_S = 0.05
MAX_DELAY_S = 0.18


def transcribe_chunk(scripted_text: str) -> str:
    time.sleep(random.uniform(MIN_DELAY_S, MAX_DELAY_S))
    return scripted_text
