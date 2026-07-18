"""
Q4 - Turns raw signals into controlled, actionable nudges.

Implements the "nudge control" requirements explicitly:
  - confidence threshold (suppress low-confidence signals)
  - duplicate suppression + cooldown (don't repeat the same nudge type
    within COOLDOWN_MS of the call clock)
  - topic grouping (only one active nudge per topic at a time)
  - priority (when multiple signals fire on the same chunk, higher-priority
    topic wins for display ordering)
  - expiry (a delivered nudge is dropped from the "active" list after
    EXPIRY_MS if not superseded)
"""
CONFIDENCE_THRESHOLD = 0.5
COOLDOWN_MS = 8000
EXPIRY_MS = 15000

NUDGE_TEXT = {
    "missed_cross_sell": "Customer mentioned a second vehicle -> Suggest the multi-vehicle offer.",
    "compliance_gap": "Pricing mentioned without required disclosure -> Remind the agent to state terms/underwriting disclosure before proceeding.",
    "rising_frustration": "Customer frustration is rising -> Acknowledge the concern before continuing.",
    "payment_difficulty": "Customer signaled payment difficulty -> Offer an approved payment-support or callback path.",
    "callback_needed": "Customer asked for a callback -> Offer to schedule a specific callback time.",
    "buying_signal": "Customer showed buying interest -> Move toward close / next steps.",
}

PRIORITY = {"compliance_gap": 0, "payment_difficulty": 1, "rising_frustration": 2,
            "missed_cross_sell": 3, "callback_needed": 3, "buying_signal": 4}


class NudgeEngine:
    def __init__(self):
        self.last_fired_at = {}   # nudge_type -> call_clock_ms of last delivery
        self.active = []          # list of {type, topic, fired_at, expires_at}
        self.all_events = []      # full audit log: every signal in, decision, reason

    def _expire_old(self, now_ms):
        self.active = [n for n in self.active if n["expires_at"] > now_ms]

    def evaluate(self, signals, now_ms):
        """
        signals: list from signal_detector.detect_signals for this chunk.
        now_ms: call-clock timestamp (ms) of this chunk.
        Returns list of nudges actually fired (post-suppression), sorted by priority.
        """
        self._expire_old(now_ms)
        fired = []

        for sig in signals:
            decision = {"signal": sig, "now_ms": now_ms}

            if sig["confidence"] < CONFIDENCE_THRESHOLD:
                decision["action"] = "suppressed_low_confidence"
                self.all_events.append(decision)
                continue

            last = self.last_fired_at.get(sig["type"])
            if last is not None and (now_ms - last) < COOLDOWN_MS:
                decision["action"] = "suppressed_cooldown"
                self.all_events.append(decision)
                continue

            # topic grouping: if another nudge on the same topic is still active, skip
            topic_active = any(n["topic"] == sig["topic"] for n in self.active)
            if topic_active and sig["type"] not in [n["type"] for n in self.active]:
                decision["action"] = "suppressed_topic_already_active"
                self.all_events.append(decision)
                continue

            nudge = {
                "type": sig["type"],
                "topic": sig["topic"],
                "text": NUDGE_TEXT[sig["type"]],
                "confidence": sig["confidence"],
                "priority": PRIORITY.get(sig["type"], 9),
                "evidence_text": sig["evidence_text"],
                "fired_at_ms": now_ms,
                "expires_at": now_ms + EXPIRY_MS,
            }
            self.last_fired_at[sig["type"]] = now_ms
            self.active.append(nudge)
            fired.append(nudge)
            decision["action"] = "fired"
            self.all_events.append(decision)

        fired.sort(key=lambda n: n["priority"])
        return fired
