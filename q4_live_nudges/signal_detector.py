"""
Q4 - Signal extraction over a rolling call transcript window.

Rule-based (keyword/regex) by design -- see common/llm_client.py for the
documented LLM upgrade path. Rule-based detection is deliberately chosen
here because it has near-zero, measurable latency (needed for the
end-to-end latency report) and is fully explainable/debuggable, at the
cost of being less nuanced than an LLM-based classifier (see Limitations).

Each detector returns zero or more `Signal` dicts: {type, confidence (0-1),
topic, evidence_text, speaker}. Confidence is a simple function of how many
distinctive keywords/patterns matched and whose turn it was.
"""
import re

CROSS_SELL_RE = re.compile(
    r"\b(second (car|vehicle)|another (car|vehicle)|two cars|my other car|"
    r"motorcycle (too|as well)|also have a (car|bike|motorcycle))\b", re.IGNORECASE)
CROSS_SELL_NEGATION_RE = re.compile(
    r"\b(my (friend|brother|sister|neighbor|cousin)'?s? (car|vehicle)|"
    r"used to have|no longer have|sold (my|the) (car|vehicle))\b", re.IGNORECASE)

DISCLOSURE_TRIGGER_RE = re.compile(r"\b(quote|premium|price|rate|discount|offer you)\b", re.IGNORECASE)
DISCLOSURE_PHRASE_RE = re.compile(
    r"\b(terms and conditions apply|subject to underwriting|not a guarantee|"
    r"final premium may vary|pending approval)\b", re.IGNORECASE)

FRUSTRATION_RE = re.compile(
    r"\b(frustrat|annoyed|ridiculous|unacceptable|again and again|sigh|"
    r"i'?ve said this (twice|three times)|not listening|fed up)\b", re.IGNORECASE)

PAYMENT_DIFFICULTY_RE = re.compile(
    r"\b(can'?t afford|lost my job|financial (difficulty|trouble)|"
    r"struggling to pay|behind on payments|tight on money)\b", re.IGNORECASE)

CALLBACK_RE = re.compile(
    r"\b(call (me )?back|not a good time|in a meeting|can you call later)\b", re.IGNORECASE)

BUYING_SIGNAL_RE = re.compile(
    r"\b(sounds good|i'?m interested|how do i sign up|when can we start|let'?s do it)\b",
    re.IGNORECASE)


def detect_signals(window, latest_speaker, latest_text):
    """
    window: list of {"speaker","text"} for the whole call so far (rolling).
    latest_speaker/latest_text: the just-arrived chunk (what triggered this call).
    Returns list of signal dicts.
    """
    signals = []
    full_customer_text = " ".join(t["text"] for t in window if t["speaker"] == "customer")
    full_agent_text = " ".join(t["text"] for t in window if t["speaker"] == "agent")

    # Missed cross-sell: only fires on the customer's OWN vehicle, not a relative's.
    if latest_speaker == "customer":
        m = CROSS_SELL_RE.search(latest_text)
        if m and not CROSS_SELL_NEGATION_RE.search(latest_text):
            signals.append({"type": "missed_cross_sell", "confidence": 0.8, "topic": "cross_sell",
                             "evidence_text": latest_text, "speaker": latest_speaker})
        elif m and CROSS_SELL_NEGATION_RE.search(latest_text):
            # matched surface pattern but negated by context -- explicitly suppressed,
            # logged at low confidence so it's visible in the false-positive analysis.
            signals.append({"type": "missed_cross_sell", "confidence": 0.15, "topic": "cross_sell",
                             "evidence_text": latest_text, "speaker": latest_speaker})

    # Compliance gap: agent mentions pricing without the disclosure phrase anywhere in the call so far.
    if latest_speaker == "agent" and DISCLOSURE_TRIGGER_RE.search(latest_text):
        if not DISCLOSURE_PHRASE_RE.search(full_agent_text):
            signals.append({"type": "compliance_gap", "confidence": 0.9, "topic": "compliance",
                             "evidence_text": latest_text, "speaker": latest_speaker})

    # Rising frustration: escalates confidence with repeated frustration mentions in the window.
    if latest_speaker == "customer":
        count = len(FRUSTRATION_RE.findall(full_customer_text))
        if FRUSTRATION_RE.search(latest_text):
            confidence = min(0.5 + 0.2 * count, 0.95)
            signals.append({"type": "rising_frustration", "confidence": confidence, "topic": "sentiment",
                             "evidence_text": latest_text, "speaker": latest_speaker})

    # Payment difficulty
    if latest_speaker == "customer" and PAYMENT_DIFFICULTY_RE.search(latest_text):
        signals.append({"type": "payment_difficulty", "confidence": 0.85, "topic": "payment",
                         "evidence_text": latest_text, "speaker": latest_speaker})

    # Callback needed
    if latest_speaker == "customer" and CALLBACK_RE.search(latest_text):
        signals.append({"type": "callback_needed", "confidence": 0.7, "topic": "callback",
                         "evidence_text": latest_text, "speaker": latest_speaker})

    # Buying signal
    if latest_speaker == "customer" and BUYING_SIGNAL_RE.search(latest_text):
        signals.append({"type": "buying_signal", "confidence": 0.75, "topic": "cross_sell",
                         "evidence_text": latest_text, "speaker": latest_speaker})

    return signals
