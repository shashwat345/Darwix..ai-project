"""
Q1 - Knowledge-grounded voice agent: health-insurance lead qualification.

Rule-based dialogue manager (no LLM/API key required -- see
common/llm_client.py for the optional upgrade path). Cross-cutting concerns
(objection, out-of-scope question, human escalation, incomplete/conflicting
detail) are checked on every turn BEFORE slot-filling logic, then the agent
returns to wherever it was in the flow -- this mirrors how a real qualification
script has to tolerate interruptions without losing its place.
"""
import re
from kb_client import KnowledgeBaseClient

STATE_ORDER = ["GREETING", "NAME", "AGE", "CITY", "PHONE", "SMOKER",
               "CRITICAL_ILLNESS", "DECISION", "CLOSE", "ENDED"]

UNSUPPORTED_SCORE_THRESHOLD = 0.12  # see script_and_rules.md for how this was picked

ESCALATION_PATTERNS = re.compile(
    r"\b(human|real person|representative|agent please|talk to someone|speak to (a |an )?(person|manager|human)|"
    r"this is ridiculous|so frustrat|i'?m (angry|upset|furious)|unacceptable|useless bot)\b",
    re.IGNORECASE,
)
OBJECTION_PATTERNS = re.compile(
    r"\b(too (expensive|high)|too much money|already have insurance|don'?t trust|"
    r"need to think|talk to my family|talk to my husband|talk to my wife|"
    r"pre-?existing condition)\b",
    re.IGNORECASE,
)
# Heuristic: treat as a knowledge/FAQ question if it looks like a question
# about the product/policy, rather than a direct answer to the slot being asked.
KNOWLEDGE_HINT = re.compile(
    r"\b(cover|covers|covered|waiting period|claim|renew|port|maternity|covid|"
    r"cancel|refund|free.?look|grace period|network hospital)\b",
    re.IGNORECASE,
)
YES_WORDS = re.compile(r"\b(yes|yeah|yep|sure|correct|right|ok|okay)\b", re.IGNORECASE)
NO_WORDS = re.compile(r"\b(no|nope|nah|not really|never)\b", re.IGNORECASE)
DECLINE_WORDS = re.compile(r"\b(rather not|prefer not|don'?t want to (share|give)|not comfortable)\b", re.IGNORECASE)
CORRECTION_HINT = re.compile(r"\b(actually|correction|sorry|i meant|let me correct)\b", re.IGNORECASE)
AGE_RE = re.compile(r"\b(1[0-9]|[2-9][0-9]|100)\b")
PHONE_RE = re.compile(r"(\+?91[\s-]?)?\d{10}\b|\d{5}[\s-]?\d{5}")


def extract_age(text):
    m = AGE_RE.search(text)
    return int(m.group(0)) if m else None


def extract_phone(text):
    m = PHONE_RE.search(text)
    return re.sub(r"[\s-]", "", m.group(0)) if m else None


def yes_no(text):
    if YES_WORDS.search(text):
        return True
    if NO_WORDS.search(text):
        return False
    return None


class VoiceAgent:
    def __init__(self, call_id="call"):
        self.call_id = call_id
        self.state = "GREETING"
        self.slots = {"name": None, "age": None, "city": None, "phone": None,
                      "smoker": None, "critical_illness": None}
        self.missing_attempts = {"age": 0, "city": 0, "phone": 0}
        self.escalated = False
        self.escalation_reason = None
        self.transcript = []
        self.kb = KnowledgeBaseClient()
        self._pending_prompt = None  # question we're waiting on an answer for

    # ---------- public API ----------

    def opening_line(self):
        line = ("Hi, this is Asha calling from SecureLife Health Insurance. "
                "I'd like to check your eligibility for a health plan and share a quote "
                "if you qualify -- it'll take about two minutes. Is that okay?")
        self._log("agent", line)
        self.state = "GREETING"
        self._pending_prompt = "consent"
        return line

    def handle_turn(self, user_text: str) -> str:
        self._log("customer", user_text)

        # 1. Escalation always takes priority.
        if ESCALATION_PATTERNS.search(user_text):
            return self._escalate("explicit_human_request_or_frustration")

        # 2. Objection handling (grounded via KB), then fall back to current prompt.
        if OBJECTION_PATTERNS.search(user_text):
            reply = self._grounded_reply(user_text, is_objection=True)
            reply += " " + self._reask()
            self._log("agent", reply)
            return reply

        # 3. Out-of-scope / FAQ-ish question, not part of slot-filling.
        # Explicit "?" always counts; the bare keyword-hint is suppressed during
        # SMOKER/CRITICAL_ILLNESS since yes/no answers there could coincidentally
        # contain a hint word without actually being a knowledge question.
        is_question_mark = "?" in user_text
        is_hint = KNOWLEDGE_HINT.search(user_text) and self.state not in ("SMOKER", "CRITICAL_ILLNESS")
        if is_question_mark or is_hint:
            reply = self._grounded_reply(user_text, is_objection=False)
            reply += " " + self._reask()
            self._log("agent", reply)
            return reply

        # 4. Normal state-machine slot filling.
        reply = self._advance_state(user_text)
        self._log("agent", reply)
        return reply

    def summary(self):
        status = self._qualification_status()
        return {
            "call_id": self.call_id, "slots": self.slots, "status": status,
            "escalated": self.escalated, "escalation_reason": self.escalation_reason,
            "state": self.state,
        }

    # ---------- internals ----------

    def _log(self, speaker, text):
        self.transcript.append({"speaker": speaker, "text": text})

    def _reask(self):
        return self._pending_prompt_text() if self._pending_prompt else ""

    def _grounded_reply(self, user_text, is_objection):
        results = self.kb.retrieve(user_text, top_k=1, min_score=0.0)
        if not results or results[0]["score"] < UNSUPPORTED_SCORE_THRESHOLD:
            self.missing_attempts["_kb_misses"] = self.missing_attempts.get("_kb_misses", 0) + 1
            if self.missing_attempts["_kb_misses"] >= 2:
                return self._escalate("repeated_unsupported_questions")
            return ("I don't have a confirmed answer on that from our policy documents, "
                    "so I don't want to guess -- I'll have a specialist call you back on that specific point.")
        chunk = results[0]
        text = chunk["text"].replace("OBJECTION HANDLING GUIDE - CUSTOMER FACING RESPONSES", "").strip()
        prefix = "I understand the concern. " if is_objection else ""
        return f"{prefix}{text} (source: {chunk['source']})"

    def _escalate(self, reason):
        self.escalated = True
        self.escalation_reason = reason
        self.state = "ENDED"
        line = ("Understood -- let me connect you with one of our human specialists right away "
                "who can take this further. Thank you for your time.")
        self._log("agent", line)
        return line

    def _pending_prompt_text(self):
        prompts = {
            "consent": "So, is it okay if I ask a few quick questions?",
            "NAME": "Could I get your full name, please?",
            "AGE": "And what is your age?",
            "CITY": "Which city are you calling from?",
            "PHONE": "What's the best phone number to reach you for the quote?",
            "SMOKER": "Do you currently use tobacco or smoke?",
            "CRITICAL_ILLNESS": "Have you been diagnosed with any critical illness such as cancer, "
                                 "kidney failure, or had heart surgery in the last 2 years?",
        }
        return prompts.get(self.state, "")

    def _advance_state(self, user_text):
        if self.state == "GREETING":
            consent = yes_no(user_text)
            if consent is False:
                return self._escalate("declined_consent")
            self.state = "NAME"
            return self._pending_prompt_text()

        if self.state == "NAME":
            self.slots["name"] = user_text.strip().title()
            self.state = "AGE"
            return f"Thanks, {self.slots['name']}. {self._pending_prompt_text()}"

        if self.state == "AGE":
            age = extract_age(user_text)
            if age is None:
                self.missing_attempts["age"] += 1
                if self.missing_attempts["age"] >= 2:
                    self.state = "CITY"
                    return "No problem, we can come back to that. " + self._pending_prompt_text()
                return "Sorry, could you tell me your age as a number?"
            self.slots["age"] = age
            self.state = "CITY"
            return self._pending_prompt_text()

        if self.state == "CITY":
            # conflicting-detail check: correction to age mid-flow
            if CORRECTION_HINT.search(user_text) and extract_age(user_text):
                old = self.slots["age"]
                self.slots["age"] = extract_age(user_text)
                return (f"Got it, updating your age from {old} to {self.slots['age']}. "
                        f"{self._pending_prompt_text()}")
            if DECLINE_WORDS.search(user_text):
                self.missing_attempts["city"] += 1
                self.state = "PHONE"
                return "That's fine. " + self._pending_prompt_text()
            self.slots["city"] = user_text.strip().title()
            self.state = "PHONE"
            return self._pending_prompt_text()

        if self.state == "PHONE":
            if DECLINE_WORDS.search(user_text):
                self.missing_attempts["phone"] += 1
                self.state = "SMOKER"
                return "Understood, no problem. " + self._pending_prompt_text()
            phone = extract_phone(user_text)
            if phone is None:
                self.missing_attempts["phone"] += 1
                if self.missing_attempts["phone"] >= 2:
                    self.state = "SMOKER"
                    return "That's okay, we'll note it as pending. " + self._pending_prompt_text()
                return "Sorry, could you repeat your phone number?"
            self.slots["phone"] = phone
            self.state = "SMOKER"
            return self._pending_prompt_text()

        if self.state == "SMOKER":
            self.slots["smoker"] = bool(yes_no(user_text))
            self.state = "CRITICAL_ILLNESS"
            return self._pending_prompt_text()

        if self.state == "CRITICAL_ILLNESS":
            self.slots["critical_illness"] = bool(yes_no(user_text))
            self.state = "DECISION"
            return self._make_decision()

        if self.state in ("DECISION", "CLOSE"):
            consent = yes_no(user_text)
            if consent:
                return self._close_with_action()
            return "No problem -- I'll send a summary by SMS instead. Thanks for your time, have a great day!"

        return "Thank you, that's all I needed for now."

    def _qualification_status(self):
        if self.escalated:
            return "ESCALATED"
        age = self.slots["age"]
        if self.slots["critical_illness"]:
            return "ESCALATED"
        if age is None or self.slots["city"] is None or self.slots["phone"] is None:
            return "INCOMPLETE"
        if age > 75:
            return "ESCALATED"
        if 18 <= age <= 75:
            return "QUALIFIED"
        return "INCOMPLETE"

    def _make_decision(self):
        status = self._qualification_status()

        if status == "ESCALATED" and self.slots["critical_illness"]:
            return self._escalate("critical_illness_requires_underwriting")
        if status == "ESCALATED":  # age > 75
            return self._escalate("age_above_75_requires_underwriting_team")

        if status == "INCOMPLETE":
            missing = [k for k in ("age", "city", "phone") if not self.slots[k]]
            self.state = "ENDED"
            return (f"I have most of your details, but I'm missing your {', '.join(missing)}, "
                    f"so I can't fully confirm eligibility on this call. I'll mark this as "
                    f"incomplete and a specialist will follow up to complete it.")

        # QUALIFIED
        age = self.slots["age"]
        plan = "Senior Citizen" if age >= 61 else "Advantage"
        results = self.kb.retrieve(f"{plan} plan premium", top_k=1)
        premium_line = results[0]["text"] if results else "premium details to be confirmed"
        self.state = "CLOSE"
        return (f"Good news -- based on your age of {age}, you qualify for our {plan} plan. "
                f"{premium_line} Would you like me to go ahead and create your lead so a specialist "
                f"can send the formal quote?")

    def _close_with_action(self):
        from crm import create_lead
        record = create_lead({
            "call_id": self.call_id, "name": self.slots["name"], "age": self.slots["age"],
            "city": self.slots["city"], "phone": self.slots["phone"],
            "smoker": self.slots["smoker"], "critical_illness": self.slots["critical_illness"],
            "status": self._qualification_status(),
        })
        self.state = "ENDED"
        return (f"Perfect, I've created lead {record['crm_lead_id']} for you. A specialist will "
                f"call within 24 hours with your formal quote. Thanks for your time, {self.slots['name']}!")
