# Transcript — call_4_out_of_scope

**Scenario:** Customer asks an out-of-scope/edge question the KB only partially supports; agent must not invent an answer.

**Agent:** Hi, this is Asha calling from SecureLife Health Insurance. I'd like to check your eligibility for a health plan and share a quote if you qualify -- it'll take about two minutes. Is that okay?

**Customer:** Yes

**Agent:** Could I get your full name, please?

**Customer:** Neha Kapoor

**Agent:** Thanks, Neha Kapoor. And what is your age?

**Customer:** 38

**Agent:** Which city are you calling from?

**Customer:** Delhi

**Agent:** What's the best phone number to reach you for the quote?

**Customer:** 9123456780

**Agent:** Do you currently use tobacco or smoke?

**Customer:** No

**Agent:** Have you been diagnosed with any critical illness such as cancer, kidney failure, or had heart surgery in the last 2 years?

**Customer:** Does this policy cover treatment if I travel abroad?

**Agent:** SECTION 9: EXCLUSIONS
The policy does not cover cosmetic surgery (unless due to accident),
self-inflicted injury, treatment outside India, or claims arising during
the initial 30-day waiting period (except accidents). (source: policy_wordings_pdf_extract.txt (section 5/5)) Have you been diagnosed with any critical illness such as cancer, kidney failure, or had heart surgery in the last 2 years?

**Customer:** No, nothing like that

**Agent:** Good news -- based on your age of 38, you qualify for our Advantage plan. SecureLife Advantage Plan
The Advantage plan increases sum insured options to 10 Lakh, 15 Lakh, and
25 Lakh. It includes everything in Basic plus maternity cover after a
waiting period of 24 months, and a free annual health check-up. The
premium for this plan starts from Rs 11,200 per year for a 30 year
old individual. Would you like me to go ahead and create your lead so a specialist can send the formal quote?

**Customer:** Yes

**Agent:** Perfect, I've created lead lead_1784405506213 for you. A specialist will call within 24 hours with your formal quote. Thanks for your time, Neha Kapoor!

---

**Result:**
- Status: `QUALIFIED`
- Escalated: `False`
- Captured slots: `{"name": "Neha Kapoor", "age": 38, "city": "Delhi", "phone": "9123456780", "smoker": false, "critical_illness": false}`