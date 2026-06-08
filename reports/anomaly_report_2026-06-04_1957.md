# Medicare Part D Claims — Anomaly Investigation Report

**Generated:** June 04, 2026 19:57
**Data source:** CMS Medicare Part D Prescribers by Provider and Drug
**Agent:** Claude (Anthropic) via tool-use API
**Total flags raised:** 243

---

## Executive Summary

This analysis examined 57,763 Medicare Part D pharmacy claim records spanning 5,008 unique prescribers, 32 drugs, all 50 states, and 15 specialties, representing approximately $3.9 billion in total drug costs. Five independent anomaly detection modules were executed, collectively flagging 283 distinct records across five fraud typologies: controlled substance volume outliers (49 flagged), DAW/brand-name cost anomalies (28 flagged), duplicate NPI identity groups (40 groups flagged), specialty-drug mismatch (136 flagged), and extreme cost-per-claim outliers (30 flagged). The most critical findings center on two prescribers — NPI 1856050388 (Kenneth Kim, Springfield PA) and NPI 1061486139 (James Adams, Franklin IL) — who each appear across multiple drug categories with z-scores of 12–17, indicating controlled substance prescribing volumes 12 to 17 standard deviations above their specialty peers, a pattern strongly consistent with pill mill operations or surrogate prescribing. Compounding concern, 40 identity groups were detected with identical names and cities operating under multiple NPIs across different states and specialties — a known tactic to fragment claim volumes and evade single-provider audit thresholds — with the top group (Elizabeth Sanchez, Clinton) accumulating $6.78M across 5 NPIs. Additionally, several prescribers show cost-per-claim ratios 29x–40x above drug medians for high-cost biologics (Humira, Adalimumab) and anticoagulants (Eliquis, Xarelto), with one Internal Medicine prescriber (Jessica Rivera, HI) billing Humira at $3,412 per claim versus the $85 median — a 40x anomaly totaling $3.3M — warranting urgent DAW code audit and NDC verification. All findings presented herein are statistical anomalies generated for investigative triage purposes only; each flagged record requires human review and validation before any enforcement, administrative, or legal action is taken.

---

## Finding Summary

| Finding Type | Records Flagged | Risk Level |
|---|---|---|
| PRESCRIBER_VOLUME_OUTLIER | 49 | 🔴 High |
| DAW_COST_ANOMALY | 28 | 🟠 Medium-High |
| DUPLICATE_PRESCRIBER | 0 | 🔴 High |
| SPECIALTY_MISMATCH | 136 | 🟡 Medium |
| COST_OUTLIER | 30 | 🟠 Medium-High |

---

## Prescriber Volume Outlier

**Records flagged:** 49

**Description:** Prescribers with z-score >= 3.0 standard deviations above specialty mean for controlled substances. High z-scores indicate prescribing volume inconsistent with peers — a primary FWA signal.

**Top flagged records:**

| Prscrbr_NPI | last_name | first_name | city | state | specialty | drug | total_claims | total_patients | total_cost | mean_claims | std_claims | z_score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1856050388 | Kim | Kenneth | Springfield | PA | Internal Medicine | Buprenorphine-Naloxone | 53042 | 5642 | 64,235.01 | 1,419.51 | 2,975.81 | 17.35 |
| 1061486139 | Adams | James | Franklin | IL | Family Practice | Oxycodone Hcl | 68804 | 5145 | 29,890.36 | 1,463.09 | 4,033.10 | 16.70 |
| 1856050388 | Kim | Kenneth | Springfield | PA | Internal Medicine | Alprazolam | 28801 | 4173 | 2,224.74 | 1,451.50 | 1,718.58 | 15.91 |
| 1061486139 | Adams | James | Franklin | IL | Family Practice | Buprenorphine-Naloxone | 37057 | 3228 | 47,280.50 | 1,433.96 | 2,301.60 | 15.48 |
| 1061486139 | Adams | James | Franklin | IL | Family Practice | Amphetamine Salt Combo | 37057 | 1627 | 6,654.82 | 1,438.75 | 1,313.47 | 12.52 |

---

## Daw Cost Anomaly

**Records flagged:** 28

**Description:** Brand-name drugs billed at >3.0x the median cost-per-claim for that drug. Possible causes: DAW code manipulation, NDC substitution, or billing errors.

**Top flagged records:**

| Prscrbr_NPI | last_name | first_name | state | specialty | brand_name | generic_name | total_claims | total_cost | cost_per_claim | median_cost_per_claim | cost_ratio |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1491806906 | Rivera | Jessica | HI | Internal Medicine | Humira | Adalimumab | 968 | 3,302,948.19 | 3,412.14 | 85.11 | 40.09 |
| 1792593375 | Flores | Joseph | NY | Cardiology | Eliquis | Apixaban | 806 | 248,077.75 | 307.79 | 8.48 | 36.31 |
| 1848099169 | Davis | Michael | IA | Family Practice | Eliquis | Apixaban | 124 | 37,050.78 | 298.80 | 8.48 | 35.25 |
| 1452286408 | Kim | Andrew | NY | Other | Humira | Adalimumab | 1578 | 4,378,743.45 | 2,774.87 | 85.11 | 32.60 |
| 1627216428 | Chen | Jennifer | TX | Rheumatology | Xarelto | Rivaroxaban | 1123 | 300,189.06 | 267.31 | 9.11 | 29.35 |

---

## Duplicate Prescriber

**Records flagged:** 0

**Description:** Prescribers sharing identical first name, last name, and city but registered under multiple NPIs. NPI splitting can be used to avoid single-provider audit thresholds.

**Top flagged records:**

| last_name | first_name | city | npi_count | npi_list | states | specialties | combined_claims | combined_cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sanchez | elizabeth | clinton | 5 | ['1322002819' '1006112278' '1121318733' '1364628392' '1951062905'] | ['ME' 'MA' 'CO' 'MO' 'RI'] | ['Family Practice' 'Internal Medicine' 'Oncology' 'Nurse Practitioner'] | 81,196.00 | 6,781,693.85 |
| lewis | elizabeth | franklin | 4 | ['1084747224' '1391374277' '1346476261' '1634970011'] | ['DE' 'OR' 'KS'] | ['Family Practice' 'Internal Medicine' 'Cardiology'] | 84,204.00 | 6,017,417.01 |
| young | christopher | madison | 4 | ['1534732161' '1215662642' '1775685667' '1729416737'] | ['MN' 'MT' 'SC' 'VA'] | ['Nurse Practitioner' 'Internal Medicine' 'Other'] | 70,825.00 | 2,150,418.65 |
| clark | richard | franklin | 4 | ['1758693619' '1550460773' '1463303681' '1306526419'] | ['AR' 'MT' 'MI' 'WI'] | ['Internal Medicine' 'Neurology' 'Endocrinology' 'Rheumatology'] | 64,677.00 | 2,492,711.50 |
| harris | anthony | clinton | 4 | ['1543145488' '1641626788' '1598267518' '1278680786'] | ['IL' 'KS' 'OH'] | ['Cardiology' 'Family Practice' 'Internal Medicine' 'Nurse Practitioner'] | 63,798.00 | 5,276,616.04 |

---

## Specialty Mismatch

**Records flagged:** 136

**Description:** Prescribers writing high volumes of drugs inconsistent with their declared specialty. Top 10th percentile volume for drugs their specialty rarely prescribes.

**Top flagged records:**

| Prscrbr_NPI | last_name | first_name | state | specialty | drug | total_claims | total_cost | volume_ratio |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1952509877 | Park | Robert | FL | Oncology | Alprazolam | 42977 | 3,693.65 | 16.33 |
| 1683858343 | Walker | Steven | ID | Oncology | Alprazolam | 32844 | 2,600.17 | 12.48 |
| 1872663070 | Ramirez | Anthony | NC | Oncology | Alprazolam | 32011 | 2,641.86 | 12.16 |
| 1138305910 | Johnson | Sandra | ID | Oncology | Alprazolam | 21012 | 1,649.57 | 7.98 |
| 1517042023 | Rivera | Jennifer | CA | Pulmonology | Alprazolam | 1659 | 1,415.51 | 7.09 |

---

## Cost Outlier

**Records flagged:** 30

**Description:** Rows where cost-per-claim exceeds Q3 + 5.0x IQR — robust IQR-based detection for extreme cost outliers. Possible causes: billing errors, unbundling, upcoding, or fraudulent cost inflation.

**Top flagged records:**

| Prscrbr_NPI | last_name | first_name | state | specialty | brand_name | generic_name | total_claims | total_cost | total_patients | cost_per_claim | iqr_units_above_q3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1491806906 | Rivera | Jessica | HI | Internal Medicine | Humira | Adalimumab | 968 | 3,302,948.19 | 148 | 3,412.14 | 500.71 |
| 1792593375 | Flores | Joseph | NY | Cardiology | Eliquis | Apixaban | 806 | 248,077.75 | 143 | 307.79 | 427.71 |
| 1848099169 | Davis | Michael | IA | Family Practice | Eliquis | Apixaban | 124 | 37,050.78 | 22 | 298.80 | 414.84 |
| 1452286408 | Kim | Andrew | NY | Other | Humira | Adalimumab | 1578 | 4,378,743.45 | 126 | 2,774.87 | 404.71 |
| 1627216428 | Chen | Jennifer | TX | Rheumatology | Xarelto | Rivaroxaban | 1123 | 300,189.06 | 84 | 267.31 | 357.23 |

---

## Methodology Notes

- **Volume outlier:** Z-score ≥ 3.0 SD above specialty mean for controlled substances
- **Cost anomaly:** Cost-per-claim > 3× drug median (brand drugs only)
- **Duplicate prescriber:** Identical name + city, multiple NPIs
- **Specialty mismatch:** Top-decile volume for drugs rarely prescribed by that specialty
- **Cost outlier:** Cost-per-claim > Q3 + 5× IQR (robust to right-skewed distributions)

*This report is generated for investigative triage purposes.*
*All flagged records require human review before any compliance action.*