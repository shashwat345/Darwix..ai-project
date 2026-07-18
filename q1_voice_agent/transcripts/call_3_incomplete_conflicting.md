# Transcript — call_3_incomplete_conflicting

**Scenario:** Customer corrects a previously given age (conflicting detail), then declines to share city/phone (incomplete lead).

**Agent:** Hi, this is Asha calling from SecureLife Health Insurance. I'd like to check your eligibility for a health plan and share a quote if you qualify -- it'll take about two minutes. Is that okay?

**Customer:** Sure

**Agent:** Could I get your full name, please?

**Customer:** Ankit

**Agent:** Thanks, Ankit. And what is your age?

**Customer:** I'm 29

**Agent:** Which city are you calling from?

**Customer:** Actually, sorry, I'm 32, not 29

**Agent:** Got it, updating your age from 29 to 32. Which city are you calling from?

**Customer:** I'd rather not say

**Agent:** That's fine. What's the best phone number to reach you for the quote?

**Customer:** I'd rather not share that either

**Agent:** Understood, no problem. Do you currently use tobacco or smoke?

**Customer:** No

**Agent:** Have you been diagnosed with any critical illness such as cancer, kidney failure, or had heart surgery in the last 2 years?

**Customer:** No

**Agent:** I have most of your details, but I'm missing your city, phone, so I can't fully confirm eligibility on this call. I'll mark this as incomplete and a specialist will follow up to complete it.

---

**Result:**
- Status: `INCOMPLETE`
- Escalated: `False`
- Captured slots: `{"name": "Ankit", "age": 32, "city": null, "phone": null, "smoker": false, "critical_illness": false}`