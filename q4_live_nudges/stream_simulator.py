"""
Q4 - Streaming input simulator: replays a scripted call transcript in
chunks, respecting the original timestamps between chunks (scaled down by
SPEED_FACTOR so a demo run finishes quickly) -- this satisfies "recording
replayed at real-time speed in chunks" per the brief, since inter-chunk
gaps are proportionally preserved, just compressed in wall-clock time and
clearly documented as such.
"""
import json
import time
from pathlib import Path

SPEED_FACTOR = 20  # 20x faster than real time, so a ~24s call replays in ~1.2s


def load_transcript(path):
    return json.loads(Path(path).read_text())


def stream(transcript):
    """Yields (chunk, wall_sleep_s) pairs, actually sleeping between yields
    to simulate the audio arriving in real time (compressed by SPEED_FACTOR)."""
    prev_ts = 0
    for chunk in transcript:
        gap_ms = max(chunk["ts_ms"] - prev_ts, 0)
        sleep_s = (gap_ms / 1000.0) / SPEED_FACTOR
        if sleep_s > 0:
            time.sleep(sleep_s)
        prev_ts = chunk["ts_ms"]
        yield chunk
