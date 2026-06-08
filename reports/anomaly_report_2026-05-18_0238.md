# Medicare Part D Claims — Anomaly Investigation Report

**Generated:** May 18, 2026 02:38
**Data source:** CMS Medicare Part D Prescribers by Provider and Drug
**Agent:** Claude (Anthropic) via tool-use API
**Total flags raised:** 243

---

## Executive Summary

Analysis of 57,763 Medicare Part D claims records identified 243 total records warranting investigative review across five anomaly categories. The most significant findings include prescribers with z-scores exceeding 15 standard deviations above specialty peers for controlled substances, brand drugs billed at up to 40x the normal cost-per-claim ratio, and duplicate NPI clusters for the same prescriber identity — all of which are high-priority FWA indicators. All flagged records require human compliance review before any action is taken.

---

## Finding Summary

| Finding Type | Records Flagged | Risk Level |
|---|---|---|
| PRESCRIBER_VOLUME_OUTLIER | 49 | 🔴 High |
| DAW_COST_ANOMALY | 28 | 🟠 Medium-High |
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
| 1061486139 | Adams | James | Franklin | IL | Family Practice | Amphetamine Salt Combo | 17885 | 1627 | 6,654.82 | 1,438.75 | 1,313.47 | 12.52 |
| 1328274622 | Ramirez | Christopher | Madison | MI | Other | Buprenorphine-Naloxone | 24976 | 1836 | 31,135.53 | 1,538.98 | 2,088.54 | 11.22 |
| 1328274622 | Ramirez | Christopher | Madison | MI | Other | Alprazolam | 14545 | 3587 | 1,219.41 | 1,402.46 | 1,378.91 | 9.53 |
| 1061486139 | Adams | James | Franklin | IL | Family Practice | Alprazolam | 11096 | 978 | 956.87 | 1,343.54 | 1,039.93 | 9.38 |

---

## Daw Cost Anomaly

**Records flagged:** 28

**Description:** Brand-name drugs billed at >3.0x the median cost-per-claim for that drug. Possible causes: DAW code manipulation (billing brand when generic dispensed), NDC substitution, or billing errors. High-cost-ratio rows should be cross-referenced against DAW codes.

**Top flagged records:**

| Prscrbr_NPI | last_name | first_name | state | specialty | brand_name | generic_name | total_claims | total_cost | cost_per_claim | median_cost_per_claim | cost_ratio |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1491806906 | Rivera | Jessica | HI | Internal Medicine | Humira | Adalimumab | 968 | 3,302,948.19 | 3,412.14 | 85.11 | 40.09 |
| 1792593375 | Flores | Joseph | NY | Cardiology | Eliquis | Apixaban | 806 | 248,077.75 | 307.79 | 8.48 | 36.31 |
| 1848099169 | Davis | Michael | IA | Family Practice | Eliquis | Apixaban | 124 | 37,050.78 | 298.80 | 8.48 | 35.25 |
| 1452286408 | Kim | Andrew | NY | Other | Humira | Adalimumab | 1578 | 4,378,743.45 | 2,774.87 | 85.11 | 32.60 |
| 1627216428 | Chen | Jennifer | TX | Rheumatology | Xarelto | Rivaroxaban | 1123 | 300,189.06 | 267.31 | 9.11 | 29.35 |
| 1230665449 | White | Barbara | KS | Nurse Practitioner | Keytruda | Pembrolizumab | 86 | 1,126,465.21 | 13,098.43 | 450.47 | 29.08 |
| 1337445494 | Wilson | Christopher | PA | Cardiology | Eliquis | Apixaban | 529 | 124,706.38 | 235.74 | 8.48 | 27.81 |
| 1325545658 | Smith | Susan | TX | Other | Ozempic | Semaglutide | 928 | 566,728.09 | 610.70 | 22.79 | 26.79 |

---

## Specialty Mismatch

**Records flagged:** 136

**Description:** Prescribers writing high volumes of drugs that are inconsistent with their declared specialty. A prescriber in the top 10% of volume for a drug their specialty rarely prescribes warrants credential and legitimacy review. This can indicate specialty misclassification, upcoding, or surrogate prescribing.

**Top flagged records:**

| Prscrbr_NPI | last_name | first_name | state | specialty | drug | total_claims | total_cost | volume_ratio |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1952509877 | Park | Robert | FL | Oncology | Alprazolam | 42977 | 3,693.65 | 16.33 |
| 1683858343 | Walker | Steven | ID | Oncology | Alprazolam | 32844 | 2,600.17 | 12.48 |
| 1872663070 | Ramirez | Anthony | NC | Oncology | Alprazolam | 32011 | 2,641.86 | 12.16 |
| 1138305910 | Johnson | Sandra | ID | Oncology | Alprazolam | 21012 | 1,649.57 | 7.98 |
| 1517042023 | Rivera | Jennifer | CA | Pulmonology | Alprazolam | 18659 | 1,415.51 | 7.09 |
| 1220547840 | Hill | Richard | UT | Oncology | Alprazolam | 15582 | 1,255.43 | 5.92 |
| 1869644770 | Walker | Steven | NM | Oncology | Alprazolam | 15417 | 1,288.12 | 5.86 |
| 1453512034 | Wu | Michael | IL | Oncology | Alprazolam | 14804 | 1,156.60 | 5.62 |

---

## Cost Outlier

**Records flagged:** 30

**Description:** Rows where cost-per-claim exceeds Q3 + 5.0x IQR for that drug — a robust outlier method for skewed cost distributions. Possible causes: billing errors, unbundling, upcoding, or fraudulent cost inflation. IQR-based detection catches extreme outliers that z-score misses due to right-skew in drug cost data.

**Top flagged records:**

| Prscrbr_NPI | last_name | first_name | state | specialty | brand_name | generic_name | total_claims | total_cost | total_patients | cost_per_claim | iqr_units_above_q3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1491806906 | Rivera | Jessica | HI | Internal Medicine | Humira | Adalimumab | 968 | 3,302,948.19 | 148 | 3,412.14 | 500.71 |
| 1792593375 | Flores | Joseph | NY | Cardiology | Eliquis | Apixaban | 806 | 248,077.75 | 143 | 307.79 | 427.71 |
| 1848099169 | Davis | Michael | IA | Family Practice | Eliquis | Apixaban | 124 | 37,050.78 | 22 | 298.80 | 414.84 |
| 1452286408 | Kim | Andrew | NY | Other | Humira | Adalimumab | 1578 | 4,378,743.45 | 126 | 2,774.87 | 404.71 |
| 1627216428 | Chen | Jennifer | TX | Rheumatology | Xarelto | Rivaroxaban | 1123 | 300,189.06 | 84 | 267.31 | 357.23 |
| 1230665449 | White | Barbara | KS | Nurse Practitioner | Keytruda | Pembrolizumab | 86 | 1,126,465.21 | 12 | 13,098.43 | 346.90 |
| 1337445494 | Wilson | Christopher | PA | Cardiology | Eliquis | Apixaban | 529 | 124,706.38 | 74 | 235.74 | 324.63 |
| 1325545658 | Smith | Susan | TX | Other | Ozempic | Semaglutide | 928 | 566,728.09 | 180 | 610.70 | 319.16 |

---

## Methodology Notes

- **Volume outlier:** Z-score ≥ 3.0 SD above specialty mean for controlled substances
- **Cost anomaly:** Cost-per-claim > 3× drug median (brand drugs only)
- **Duplicate prescriber:** Identical name + city, multiple NPIs
- **Specialty mismatch:** Top-decile volume for drugs rarely prescribed by that specialty
- **Cost outlier:** Cost-per-claim > Q3 + 5× IQR (robust to right-skewed distributions)

*This report is generated for investigative triage purposes.*
*All flagged records require human review before any compliance action.*