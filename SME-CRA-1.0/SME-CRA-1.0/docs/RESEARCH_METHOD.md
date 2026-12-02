# Research evidence, assumptions and model methodology

## Research question

How can SMEs assess and prioritize cybersecurity risks and select feasible mitigations despite limited budgets and security expertise?

## Data types

1. **Published organizational statistics** — cited Indian and UK survey results, CERT-In official incident counts, NIST guidance. The seed copies a small curated subset only; it does not replicate underlying respondent-level data.
2. **Documented case** — HHS small-practice ransomware and exposed-server cases, plus larger-organization phishing and third-party cases with explicit non-SME labels. Incident and publication dates are retained separately. Financial settlement is not entered as breach loss.
3. **Synthetic data** — 30 reproducibly generated Indian fictional profiles, 36 answers each, 180 risk records across six sectors. Names and calculated ratings are **not observed business data**.
4. **User-entered records** — manually created organizations and assessments are not research samples unless later collected under an approved study protocol.

## Primary research resources (exact links)

- [Tata Tele Business Services / CyberMedia Research, SME Digital Insights 2026](https://www.tatatelebusiness.com/whitepapers/from-reactive-to-real-time-the-strategic-imperative-for-sme-cybersecurity/)
- [Government of India / CERT-In incident figures, March 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2244504&lang=1)
- [UK Cyber Security Breaches Survey 2025–2026](https://www.gov.uk/government/statistics/cyber-security-breaches-survey-20252026/cyber-security-breaches-survey-20252026)
- [NIST CSF 2.0, Small Business Quick-Start Guide](https://csrc.nist.gov/pubs/sp/1300/final)
- [HHS Comprehensive Neurology enforcement case](https://www.hhs.gov/press-room/ocr-hipaa-racap-np.html)

## Maturity calculation

Functions and research-assigned weights: Govern 15%, Identify 15%, Protect 25%, Detect 15%, Respond 15%, Recover 15%. Answer scores range 0–4. Function score = (sum score / (4 × number of scored applicable questions)) × 100. Weighted total uses observed functions; any unknown response makes the assessment provisional. N/A requires documented justification. **Neither these weights nor resulting scores are an official NIST maturity score or certification.**

## Risk scoring

Exposure, control gap, threat activity ∈ [1,5].

`Likelihood = clamp(round_half_up(0.30 × exposure + 0.50 × control_gap + 0.20 × threat_activity), 1, 5)`

The five impact dimensions each use 1–5 ordinal scores: financial, operational, privacy, legal and reputation. **Impact = max(five dimension ratings)**.

`Risk Score = Likelihood × Impact`.

Low 1–4, Moderate 5–9, High 10–16, Critical 17–25. This is an ordinal ranking device, not a measured annual cyberattack probability. For v1, the six seed risks per SME use assessor-proxy gaps derived from relevant function-level question scores. New risk ratings may be manually entered and require evidence review.

Residual risk in the seeded records is explicitly **projected**, not verified. No control benefits are represented as measured results.

## Financial model

`Expected Annual Loss = independent estimated annual event probability × conditional monetary loss`.

`Annual loss reduction = EAL before – EAL after`.

`Net annual benefit = loss reduction – annual control cost`.

`ROI % = 100 × net annual benefit / annual control cost` when annual cost > 0. If annual cost is zero, ROI is undefined.

Probabilities and loss amounts in all five demo cases are **fabricated illustrative assumptions** and should not be generalized to SME populations. The severity category never becomes a probability.

## Method limitations

- The questionnaire is project-authored and not validated as a diagnostic instrument.
- Synthetic records cannot establish statistical relationships, predictive accuracy or population incidence rates.
- The risk model uses judgment-based scales and assumed weightings; industry-specific validation is a future activity.
- The mitigation planner is a simple greedy control-priority/cost heuristic. It is not yet a portfolio-level expected-loss optimizer or a control-efficacy study.
- No scan or penetration test is performed against real organizations.
- Research charts show only like-for-like statistics; study measurements from different countries and periods are not pooled.
- For real SME use, obtain informed consent and avoid storing personal or confidential credentials in assessment notes.
