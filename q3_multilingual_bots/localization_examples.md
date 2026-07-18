# Q3 — Localization Examples (adaptation vs. literal translation)

Three examples per market. "Literal translation" = mechanically translating the Q1
English script; "Localized" = what the bots in `ph_bot.py`/`id_bot.py` actually say.

## Philippines (Taglish, life insurance / bancassurance)

**1. Opening line**
- Literal translation: *"Magandang umaga. Ito si Mia mula sa BPI-SecureLife. Nais naming
  tanungin kayo ng mga katanungan tungkol sa segurong pangkabuhayan."* (stiff, overly
  formal Tagalog no one actually speaks on a bank-referral call)
- Localized (used): *"Magandang araw po! Ito po si Mia, calling on behalf of
  BPI-SecureLife bancassurance. Nakita po namin sa bank referral n'yo na open kayo for
  a life insurance na may savings component..."* — natural Taglish, keeps "bancassurance,"
  "referral," and "life insurance" in English (as Filipino bank customers actually hear
  them), uses the "po" politeness marker throughout.

**2. Objection response**
- Literal translation: *"Nauunawaan ko ang inyong alalahanin tungkol sa presyo. Ang
  aming patakaran ay may halaga ng pananalapi."*
- Localized (used): *"Understandable po 'yan. Pero po, ang ganda dito sa policy namin,
  may guaranteed cash value siya after 10 years, plus may rider po kayo for critical
  illness..."* — keeps "policy," "guaranteed cash value," "rider," "critical illness" in
  English (industry terms Filipinos use in English even in Tagalog conversation), and
  opens with the English word "Understandable" then code-switches, which is how
  Taglish sales conversations actually flow rather than pure-Tagalog sentences.

**3. Closing / payment framing**
- Literal translation: *"Salamat sa inyong oras. Magpapadala kami ng kumpirmasyon sa
  maikling mensahe."*
- Localized (used): *"Salamat po sa oras n'yo! Magpapadala po kami ng SMS confirmation.
  Ingat po!"* — "SMS confirmation" stays in English (that's the term used on receipts/
  apps), "ingat po" (take care) is the natural sign-off, not a translated pleasantry.

## Indonesia (formal + colloquial Bahasa, multifinance)

**1. Opening line**
- Literal translation: *"Selamat siang. Kami menelepon tentang cicilan mobil Anda yang
  terlambat. Sisa yang harus dibayar adalah satu juta delapan ratus lima puluh ribu
  rupiah."* (grammatically correct but reads like a translated form letter)
- Localized (used): *"Selamat siang, Bapak/Ibu. Saya Sari dari PT Sentosa Multifinance.
  Menghubungi terkait angsuran kendaraan Bapak/Ibu yang jatuh tempo tanggal 15 kemarin,
  dengan sisa cicilan bulan ini sebesar Rp 1.850.000..."* — uses "Bapak/Ibu" (respectful
  address), "angsuran"/"cicilan" and "jatuh tempo" (the actual finance vocabulary
  customers hear from banks/multifinance companies), Rupiah formatted with periods as
  Indonesians write it (Rp 1.850.000), not a converted/explained amount.

**2. Objection response (denda / late fee)**
- Literal translation: *"Saya mengerti kekhawatiran Anda tentang denda. Itu adalah
  kebijakan perusahaan kami."* (curt, sounds like it's dismissing the customer)
- Localized (used): *"Saya paham kondisinya, Pak/Bu. Untuk denda keterlambatan, itu
  sesuai perjanjian pembiayaan di awal, tapi kalau memang belum ada dana penuh, kita
  bisa atur skema cicilan denda terpisah atau perpanjang tenor sedikit..."* — offers a
  concrete de-escalation path (extend "tenor") rather than just restating policy, uses
  "pembiayaan" and "tenor" (loanwords from the finance sector), softer register with
  "Pak/Bu" and "kalau memang belum ada dana penuh" (acknowledging the real situation)
  instead of a flat corporate line.

**3. Colloquial customer input handling**
- A customer in `id_call_1` says *"Iya bu, boleh, tapi buruan ya"* (colloquial, informal
  "buruan" = "hurry up/let's be quick") and *"Udah cukup itu aja bu, makasih"* (colloquial
  contractions: "udah" for "sudah"). The bot's `YES`/`NO` intent matcher in `id_bot.py`
  is written against colloquial forms (`iya`, `oke`, `ga`, `gak`, `belum`) alongside
  formal ones (`ya`, `tidak`) — a literal-translation approach modeled only on formal
  textbook Bahasa would have failed to recognize "buruan ya" or "udah" as affirmatives.

See `transcripts/` for the full recorded (text-simulated) calls these are drawn from.
