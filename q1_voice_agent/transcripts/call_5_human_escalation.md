# Transcript — call_5_human_escalation

**Scenario:** Customer explicitly asks for a human agent mid-flow.

**Agent:** Hi, this is Asha calling from SecureLife Health Insurance. I'd like to check your eligibility for a health plan and share a quote if you qualify -- it'll take about two minutes. Is that okay?

**Customer:** Sure, go ahead

**Agent:** Could I get your full name, please?

**Customer:** Vikram

**Agent:** Thanks, Vikram. And what is your age?

**Customer:** 52

**Agent:** Which city are you calling from?

**Customer:** Chennai

**Agent:** What's the best phone number to reach you for the quote?

**Customer:** 9988776655

**Agent:** Do you currently use tobacco or smoke?

**Customer:** Actually, can I just talk to a human agent about this?

**Agent:** Understood -- let me connect you with one of our human specialists right away who can take this further. Thank you for your time.

---

**Result:**
- Status: `ESCALATED`
- Escalated: `True` (reason: `explicit_human_request_or_frustration`)
- Captured slots: `{"name": "Vikram", "age": 52, "city": "Chennai", "phone": "9988776655", "smoker": null, "critical_illness": null}`