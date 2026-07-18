# Q1 — Script & Business Rules (Health-Insurance Lead Qualification)

The assessment PDF references "the provided script and business rules" without
attaching an actual script — no script/rules file was included in the assessment
document. The rules below are authored to be realistic and are the same
`qualification_rules.txt` file indexed into the Q2 knowledge base, so the voice
agent's qualification logic and its grounded answers are drawn from **one shared
source of truth** rather than being duplicated/hardcoded in two places.

## Call script (state machine — see `agent.py::STATE_ORDER`)

1. **Greeting** — introduce SecureLife, state purpose (health insurance eligibility
   check), ask permission to continue.
2. **Collect name**
3. **Collect age**
4. **Collect city** (residency check)
5. **Collect phone number** (contact for callback / quote delivery)
6. **Collect smoker/tobacco status**
7. **Collect critical-illness status** (cancer / kidney failure / heart surgery in
   last 2 years)
8. **Qualification decision** (rule-based, see below)
9. **Plan recommendation + premium** (grounded in Q2 KB `product` chunks)
10. **Close / business action** — offer to create a lead / schedule a callback

At any point, the agent must also handle: objections, out-of-scope questions,
incomplete/conflicting answers, and requests for a human. These are cross-cutting,
not tied to one state — see `agent.py::handle_turn`.

## Business rules (source: `qualification_rules.txt`, also in the KB)

- Age 18–65 → eligible for Basic/Advantage plans.
- Age 61–75 → eligible **only** for the Senior Citizen plan.
- Age > 75 → not eligible for a new policy; refer to underwriting team (escalate).
- Must be an Indian resident with valid ID (assumed from city/contact capture).
- Smokers/tobacco users are insurable with a 15–25% premium loading (disclosed, not
  quoted precisely without underwriting).
- Existing diagnosed critical illness (cancer, kidney failure, heart surgery in the
  last 2 years) → **cannot** be instant-quoted; requires medical underwriting →
  **escalate to a human specialist**, do not fabricate a quote or waiting-period claim.
- Lead is **QUALIFIED** if: age in range, city + phone captured, no disqualifying
  critical illness.
- Lead is **INCOMPLETE** if age, city, or phone is missing after being asked twice.
- Lead is **ESCALATED** if: critical illness needing underwriting, explicit request
  for a human, detected frustration/anger, or the question is outside what the
  knowledge base can support (grounded fallback, see below).

## Grounded objection handling & fallback

Objection responses and FAQ answers are **not hardcoded in the agent's prompt/logic**.
`agent.py` calls the Q2 retrieval service (`serve.py`, `POST /retrieve`) for any
knowledge question or objection, and only reads back a chunk if its similarity score
clears `UNSUPPORTED_SCORE_THRESHOLD` (0.12). Below that bar, the agent says it doesn't
have a confirmed answer and offers a human callback — it never invents policy details.
This threshold was chosen empirically from `q2_knowledge_base/retrieval_tests.md`:
correct matches scored 0.20–0.70, the one wrong match scored 0.084–0.20 range but was
for the wrong record, illustrating that score alone doesn't fully solve precision —
documented as a known limitation.
