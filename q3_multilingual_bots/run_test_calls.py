"""
Q3 - Drives ph_bot.py and id_bot.py through 2 scripted calls each, covering
(across the 4 calls combined): cooperative customer, sector-specific objection,
mixed English/finance terms, colloquial speech, human escalation, and an
Indonesian regional-accent note. Writes transcripts/*.md + a JSON summary.
"""
import json
from pathlib import Path
from ph_bot import PHBancaBot
from id_bot import IDMultifinanceBot

OUT = Path(__file__).resolve().parent / "transcripts"
OUT.mkdir(exist_ok=True)

PH_CALLS = {
    "ph_call_1_cooperative_taglish": {
        "description": "Cooperative customer, natural Taglish code-switching, bancassurance referral.",
        "turns": ["Sure po, go ahead!", "Spouse ko po, si Maria", "Around 2000 pesos siguro po monthly",
                  "Sige po, callback na lang po, thank you!"],
    },
    "ph_call_2_objection_escalation": {
        "description": "Premium objection, then explicit request for a human agent.",
        "turns": ["Opo, pwede", "Yung mga anak ko po, dalawa", "Ang mahal naman po nun ah, baka may mas mura?",
                  "Sige po pero gusto ko na lang makausap yung human agent, medyo confusing eh"],
    },
}

ID_CALLS = {
    "id_call_1_cooperative_colloquial_accent": {
        "description": "Cooperative but colloquial/informal Bahasa, spoken with a Medan-accent note (regional accent test).",
        "turns": [
            ("Iya bu, boleh, tapi buruan ya", "Medan-accented Indonesian: harder consonants, 'kan' particle usage"),
            ("Sekitar tanggal 18-19 lah bu, abis gajian", "Medan-accented Indonesian: rising intonation on statement-final syllables"),
            ("Udah cukup itu aja bu, makasih", None),
        ],
    },
    "id_call_2_objection_terms_escalation": {
        "description": "Objection about denda (late fee) mixing finance loanwords, then human escalation.",
        "turns": [
            ("Iya", None),
            ("Kok dendanya gede banget sih, tenor saya kan masih panjang, DP saya juga udah gede kemarin", None),
            ("Ga usah, mending saya mau bicara sama CS manusia aja deh", None),
        ],
    },
}


def run_ph(call_id, spec):
    bot = PHBancaBot(call_id=call_id)
    bot.opening_line()
    for turn in spec["turns"]:
        bot.handle_turn(turn)
        if bot.state == "ENDED":
            break
    return bot


def run_id(call_id, spec):
    bot = IDMultifinanceBot(call_id=call_id)
    bot.opening_line()
    for turn in spec["turns"]:
        text, accent = turn if isinstance(turn, tuple) else (turn, None)
        bot.handle_turn(text, accent_note=accent)
        if bot.state == "ENDED":
            break
    return bot


def write_transcript(call_id, description, bot):
    lines = [f"# Transcript — {call_id}", "", f"**Scenario:** {description}", ""]
    for entry in bot.transcript:
        speaker = "Agent" if entry["speaker"] == "agent" else "Customer"
        line = f"**{speaker}:** {entry['text']}"
        if entry.get("accent_note"):
            line += f"  \n*[ASR note: {entry['accent_note']}]*"
        lines.append(line)
        lines.append("")
    lines.append("---")
    lines.append(f"**Result:** state=`{bot.state}` escalated=`{bot.escalated}` slots=`{json.dumps(bot.slots)}`")
    (OUT / f"{call_id}.md").write_text("\n".join(lines))


def main():
    summaries = {}
    for call_id, spec in PH_CALLS.items():
        bot = run_ph(call_id, spec)
        write_transcript(call_id, spec["description"], bot)
        summaries[call_id] = bot.summary()
        print(f"{call_id}: state={bot.state} escalated={bot.escalated}")
    for call_id, spec in ID_CALLS.items():
        bot = run_id(call_id, spec)
        write_transcript(call_id, spec["description"], bot)
        summaries[call_id] = bot.summary()
        print(f"{call_id}: state={bot.state} escalated={bot.escalated}")
    (OUT / "all_call_summaries.json").write_text(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()
