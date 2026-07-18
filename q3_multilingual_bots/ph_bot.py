"""
Q3 - Philippines bot: life insurance / bancassurance, natural Taglish.

Text-simulated dialogue manager (see README/ASR_TTS_CONFIG for why -- no
telephony/audio infra in this environment). Deliberately NOT a translation
of the Q1 English script: greetings, politeness markers, objection framing,
and terminology are written the way a Filipino bancassurance agent actually
speaks (heavy natural code-switching, "po/opo" politeness, peso amounts),
not a Tagalog translation of English sentences. See localization_examples.md
for explicit before/after comparisons.
"""
import re

ESCALATION_PATTERNS = re.compile(
    r"\b(kausapin.*tao|human|customer service|talk to (a )?(person|agent)|"
    r"pwede ba mag-?live agent|ay ang lakas ng loob)\b", re.IGNORECASE)
OBJECTION_PATTERNS = re.compile(
    r"\b(mahal naman|ang mahal|too expensive|wala na akong pera|"
    r"may insurance na ko sa work|need ko pa mag-isip)\b", re.IGNORECASE)
YES = re.compile(r"\b(oo|opo|sige|yes|okay lang|go)\b", re.IGNORECASE)
NO = re.compile(r"\b(hindi|ayoko|no|di muna)\b", re.IGNORECASE)


class PHBancaBot:
    """Bancassurance life-insurance lead-qualification flow, Taglish."""

    def __init__(self, call_id="ph_call"):
        self.call_id = call_id
        self.state = "GREETING"
        self.transcript = []
        self.escalated = False
        self.slots = {"beneficiary": None, "monthly_budget": None}

    def _log(self, speaker, text):
        self.transcript.append({"speaker": speaker, "text": text})

    def opening_line(self):
        line = ("Magandang araw po! Ito po si Mia, calling on behalf of BPI-SecureLife "
                "bancassurance. Nakita po namin sa bank referral n'yo na open kayo for a "
                "life insurance na may savings component. Okay lang po ba na tanungin "
                "ko kayo ng ilang questions, mga two minutes lang po?")
        self._log("agent", line)
        self._pending = "consent"
        return line

    def handle_turn(self, user_text):
        self._log("customer", user_text)

        if ESCALATION_PATTERNS.search(user_text):
            reply = ("Naiintindihan ko po. Wait lang po, ico-connect ko po kayo sa isa "
                      "sa human specialists namin para ma-assist kayo nang maayos. Salamat po sa oras n'yo!")
            self.escalated = True
            self.state = "ENDED"
            self._log("agent", reply)
            return reply

        if OBJECTION_PATTERNS.search(user_text):
            reply = ("Understandable po 'yan. Pero po, ang ganda dito sa policy namin, "
                      "may guaranteed cash value siya after 10 years, plus may rider po kayo "
                      "for critical illness na optional lang idagdag. Kung medyo mataas po "
                      "yung premium, pwede naman po natin i-adjust yung coverage amount para "
                      "mas bagay sa budget n'yo -- gusto n'yo po bang ipakita ko yung mas "
                      "mababang option?")
            self._log("agent", reply)
            return reply

        if self.state == "GREETING":
            if NO.search(user_text) and not YES.search(user_text):
                self.state = "ENDED"
                reply = "Sige po, no worries! Balik na lang po kami some other time. Ingat po!"
                self._log("agent", reply)
                return reply
            self.state = "BENEFICIARY"
            reply = "Salamat po! Sino po yung gusto n'yong i-beneficiary -- spouse, anak, or parents?"
            self._log("agent", reply)
            return reply

        if self.state == "BENEFICIARY":
            self.slots["beneficiary"] = user_text.strip()
            self.state = "BUDGET"
            reply = ("Noted po, si " + self.slots["beneficiary"] + " po ang beneficiary. Ngayon po, "
                     "magkano po yung comfortable monthly budget n'yo for the premium -- "
                     "around 1,500 to 3,000 pesos po ba, or mas mataas?")
            self._log("agent", reply)
            return reply

        if self.state == "BUDGET":
            self.slots["monthly_budget"] = user_text.strip()
            self.state = "CLOSE"
            reply = (f"Perfect po! Based sa budget n'yo na {self.slots['monthly_budget']}, "
                     f"pwede po kayo mag-avail ng BPI-SecureLife Assurance Plan na may 500,000 "
                     f"coverage, plus optional critical illness rider. Gusto n'yo na po ba "
                     f"i-schedule yung branch visit para ma-finalize natin, or okay lang po "
                     f"kayo sa callback na lang?")
            self._log("agent", reply)
            return reply

        if self.state == "CLOSE":
            self.state = "ENDED"
            reply = "Salamat po sa oras n'yo! Magpapadala po kami ng SMS confirmation. Ingat po!"
            self._log("agent", reply)
            return reply

        return "Salamat po, wala na po akong iba pang tanong for now."

    def summary(self):
        return {"call_id": self.call_id, "state": self.state, "escalated": self.escalated, "slots": self.slots}
