"""
Q3 - Indonesia bot: multifinance installment reminder/collections, formal +
colloquial Bahasa Indonesia with finance English loanwords.

A regional-accent test is represented via an `accent_note` field passed
alongside the (simulated) ASR transcript -- since real audio isn't available
in this environment, the bot's behavior (does it stay in-language, does it
correctly parse colloquial terms) is what's actually being tested, while the
accent itself is documented qualitatively (see ASR_TTS_CONFIG.md).
"""
import re

ESCALATION_PATTERNS = re.compile(
    r"\b(mau bicara.*(cs|manusia|orang)|customer service|human agent|"
    r"tolong sambungkan ke (cs|manusia))\b", re.IGNORECASE)
OBJECTION_PATTERNS = re.compile(
    r"\b(belum ada uang|ga ada duit|nunggak dulu|mahal bgt|kemahalan|"
    r"kenapa ada denda|dendanya gede banget)\b", re.IGNORECASE)
YES = re.compile(r"\b(iya|ya|oke|siap|boleh|bisa)\b", re.IGNORECASE)
NO = re.compile(r"\b(gak|tidak|belum|engga|ga bisa)\b", re.IGNORECASE)


class IDMultifinanceBot:
    """Installment (cicilan) reminder / follow-up flow, formal + colloquial Bahasa."""

    def __init__(self, call_id="id_call"):
        self.call_id = call_id
        self.state = "GREETING"
        self.transcript = []
        self.escalated = False
        self.slots = {"promise_to_pay_date": None}

    def _log(self, speaker, text, accent_note=None):
        entry = {"speaker": speaker, "text": text}
        if accent_note:
            entry["accent_note"] = accent_note
        self.transcript.append(entry)

    def opening_line(self):
        line = ("Selamat siang, Bapak/Ibu. Saya Sari dari PT Sentosa Multifinance. "
                "Menghubungi terkait angsuran kendaraan Bapak/Ibu yang jatuh tempo "
                "tanggal 15 kemarin, dengan sisa cicilan bulan ini sebesar Rp 1.850.000. "
                "Apakah ini waktu yang tepat untuk bicara sebentar?")
        self._log("agent", line)
        return line

    def handle_turn(self, user_text, accent_note=None):
        self._log("customer", user_text, accent_note=accent_note)

        if ESCALATION_PATTERNS.search(user_text):
            reply = ("Baik, saya mengerti. Saya sambungkan dulu ya ke tim customer service "
                      "kami supaya bisa dibantu lebih lanjut. Terima kasih atas waktunya.")
            self.escalated = True
            self.state = "ENDED"
            self._log("agent", reply)
            return reply

        if OBJECTION_PATTERNS.search(user_text):
            reply = ("Saya paham kondisinya, Pak/Bu. Untuk denda keterlambatan, itu sesuai "
                      "perjanjian pembiayaan di awal, tapi kalau memang belum ada dana penuh, "
                      "kita bisa atur skema cicilan denda terpisah atau perpanjang tenor sedikit "
                      "supaya angsuran bulanan lebih ringan. Mau saya bantu cek opsi "
                      "perpanjangan tenor-nya?")
            self._log("agent", reply)
            return reply

        if self.state == "GREETING":
            if NO.search(user_text) and not YES.search(user_text):
                self.state = "ENDED"
                reply = "Baik, saya akan telepon kembali di waktu yang lebih pas ya. Terima kasih."
                self._log("agent", reply)
                return reply
            self.state = "PROMISE"
            reply = ("Terima kasih. Untuk angsuran bulan ini, kira-kira kapan Bapak/Ibu bisa "
                     "melakukan pembayaran? Kalau bisa sebelum tanggal 20 supaya tidak kena "
                     "denda tambahan.")
            self._log("agent", reply)
            return reply

        if self.state == "PROMISE":
            self.slots["promise_to_pay_date"] = user_text.strip()
            self.state = "CLOSE"
            reply = (f"Baik, saya catat ya, rencana bayar sekitar {self.slots['promise_to_pay_date']}. "
                     f"Nanti akan saya kirimkan juga link pembayaran lewat SMS/WhatsApp. "
                     f"Ada lagi yang bisa saya bantu?")
            self._log("agent", reply)
            return reply

        if self.state == "CLOSE":
            self.state = "ENDED"
            reply = "Baik, terima kasih atas waktunya. Selamat siang!"
            self._log("agent", reply)
            return reply

        return "Terima kasih, itu saja untuk saat ini."

    def summary(self):
        return {"call_id": self.call_id, "state": self.state, "escalated": self.escalated, "slots": self.slots}
