"""
Q1 - Drives agent.py through 5 scripted calls covering the required test
coverage (cooperative, objection, incomplete/conflicting, out-of-scope,
human-assistance), and writes a transcript .md file + JSON summary per call.
This is REAL execution of the dialogue manager -- not hand-written transcripts.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agent import VoiceAgent

TRANSCRIPT_DIR = Path(__file__).resolve().parent / "transcripts"
TRANSCRIPT_DIR.mkdir(exist_ok=True)

CALLS = {
    "call_1_cooperative": {
        "description": "Cooperative customer, straightforward qualified flow.",
        "turns": ["Yes, sure, go ahead.", "Priya Sharma", "I am 34 years old", "Bangalore",
                  "9876543210", "No, I don't smoke", "No, nothing like that", "Yes, please go ahead"],
    },
    "call_2_objection": {
        "description": "Customer raises a price objection mid-flow; agent handles it (grounded) then resumes.",
        "turns": ["Yeah okay", "Rahul Verma", "I'm 45",
                  "Your premium is too high compared to other companies", "Mumbai", "9812345678",
                  "No", "No", "Yes"],
    },
    "call_3_incomplete_conflicting": {
        "description": "Customer corrects a previously given age (conflicting detail), then declines to share city/phone (incomplete lead).",
        "turns": ["Sure", "Ankit", "I'm 29", "Actually, sorry, I'm 32, not 29", "I'd rather not say",
                  "I'd rather not share that either", "No", "No"],
    },
    "call_4_out_of_scope": {
        "description": "Customer asks an out-of-scope/edge question the KB only partially supports; agent must not invent an answer.",
        "turns": ["Yes", "Neha Kapoor", "38", "Delhi", "9123456780", "No",
                  "Does this policy cover treatment if I travel abroad?", "No, nothing like that", "Yes"],
    },
    "call_5_human_escalation": {
        "description": "Customer explicitly asks for a human agent mid-flow.",
        "turns": ["Sure, go ahead", "Vikram", "52", "Chennai", "9988776655",
                  "Actually, can I just talk to a human agent about this?"],
    },
}


def run_call(call_id, spec):
    agent = VoiceAgent(call_id=call_id)
    opening = agent.opening_line()
    for turn in spec["turns"]:
        agent.handle_turn(turn)
        if agent.state == "ENDED":
            break
    summary = agent.summary()

    lines = [f"# Transcript — {call_id}", "", f"**Scenario:** {spec['description']}", ""]
    for entry in agent.transcript:
        speaker = "Agent" if entry["speaker"] == "agent" else "Customer"
        lines.append(f"**{speaker}:** {entry['text']}")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("**Result:**")
    lines.append(f"- Status: `{summary['status']}`")
    lines.append(f"- Escalated: `{summary['escalated']}`" + (f" (reason: `{summary['escalation_reason']}`)" if summary['escalated'] else ""))
    lines.append(f"- Captured slots: `{json.dumps(summary['slots'])}`")

    (TRANSCRIPT_DIR / f"{call_id}.md").write_text("\n".join(lines))
    return summary


def main():
    all_summaries = {}
    for call_id, spec in CALLS.items():
        summary = run_call(call_id, spec)
        all_summaries[call_id] = summary
        print(f"{call_id}: status={summary['status']} escalated={summary['escalated']}")
    (TRANSCRIPT_DIR / "all_call_summaries.json").write_text(json.dumps(all_summaries, indent=2))


if __name__ == "__main__":
    main()
