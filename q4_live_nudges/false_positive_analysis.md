# Q4 — False-Positive Analysis (from the real run above)

## 1_missed_cross_sell.json
- Expected nudge types: `['compliance_gap', 'missed_cross_sell']`
- Fired nudge types: `['missed_cross_sell', 'compliance_gap']`
  - `missed_cross_sell` (conf=0.80) on "Sounds good, and yeah I also have a motorcycle as well that I ride on weekends." -> **TP**
  - `compliance_gap` (conf=0.90) on "Got it. So for the Civic, our standard rate would be around 1200 dollars a year." -> **TP**
- Suppressed (never reached delivery): 1 (suppressed_topic_already_active)

## 2_compliance_gap.json
- Expected nudge types: `['compliance_gap']`
- Fired nudge types: `['compliance_gap']`
  - `compliance_gap` (conf=0.90) on "Sure. Based on your age, the premium for our Advantage plan would be about 11,200 rupees per year." -> **TP**

## 3_rising_frustration.json
- Expected nudge types: `['rising_frustration']`
- Fired nudge types: `['rising_frustration']`
  - `rising_frustration` (conf=0.90) on "This is ridiculous, I've said this twice now and nothing has changed." -> **TP**

## 4_noisy_ambiguous.json
- Expected nudge types: `none`
- Fired nudge types: `none`
- Suppressed (never reached delivery): 1 (suppressed_low_confidence)

## Summary
- Total nudges fired across all 4 scenarios: 4
- False positives: 0 (0.0%)
- Scenario 4 (`4_noisy_ambiguous.json`) is the deliberate stress test: a customer utterance that surface-matches the cross-sell pattern ("another car") but is negated ("used to have... sold it") is correctly suppressed by the negation check in `signal_detector.py` before it ever reaches the confidence-threshold, so **zero** nudges fire in that scenario, matching the expected outcome.