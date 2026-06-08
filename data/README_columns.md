# Part D Claims Dataset — Column Reference

Mirrors CMS Medicare Part D Prescribers by Provider and Drug (2022) schema.

| Column | Type | Description |
|--------|------|-------------|
| Prscrbr_NPI | string | National Provider Identifier (10-digit unique prescriber ID) |
| Prscrbr_Last_Org_Name | string | Prescriber last name or organization name |
| Prscrbr_First_Name | string | Prescriber first name |
| Prscrbr_City | string | City where prescriber practices |
| Prscrbr_State_Abrvtn | string | 2-letter state abbreviation |
| Prscrbr_Type | string | Prescriber specialty (e.g. Internal Medicine, Cardiology) |
| Brnd_Name | string | Brand/trade name of drug (blank if generic only) |
| Gnrc_Name | string | Generic (USAN) drug name |
| Tot_Clms | int | Total claims (fills + refills) for this NPI+drug combination |
| Tot_30day_Fills | float | Standardized 30-day fill equivalents |
| Tot_Day_Suply | int | Total days supply across all claims |
| Tot_Drug_Cst | float | Total drug cost paid (all payers) |
| Tot_Benes | int | Total unique Medicare beneficiaries |
| GE65_Tot_Clms | int | Total claims for beneficiaries aged 65+ |
| GE65_Tot_30day_Fills | float | 30-day fills for 65+ beneficiaries |
| GE65_Tot_Drug_Cst | float | Drug cost for 65+ beneficiaries |
| GE65_Tot_Day_Suply | int | Days supply for 65+ beneficiaries |
| GE65_Tot_Benes | int | Unique 65+ beneficiaries |

## Seeded Anomaly Types (in ground truth file only)
| Type | Description |
|------|-------------|
| VOLUME_OUTLIER | Prescriber writing 10-25x specialty average for controlled substances |
| DAW_COST_ANOMALY | Brand drug billed at 3-6x normal cost (DAW/NDC mismatch signal) |
| DUPLICATE_PRESCRIBER | Same name+city with two different NPIs splitting claims |
| SPECIALTY_MISMATCH | Oncologist with high-volume primary care prescribing |
| COST_OUTLIER | Extreme cost-per-claim ratio (billing error or fraud signal) |
| NORMAL | Baseline — no anomaly |

## Real CMS Data
When ready to swap in real data:
Landing page: https://data.cms.gov/provider-summary-by-type-of-service/medicare-part-d-prescribers/medicare-part-d-prescribers-by-provider-and-drug
Download 2022 CSV, rename to part_d_claims.csv, re-run load step. Schema is identical.
