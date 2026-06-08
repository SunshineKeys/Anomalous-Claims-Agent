"""
Tool 5: run_specialty_mismatch
Flags prescribers writing high volumes of drugs that are inconsistent
with their declared specialty.
Example: Oncologist as a top prescriber of benzodiazepines or stimulants.
Method: for each drug, identify which specialties account for >90% of claims,
then flag prescribers from unexpected specialties writing unusually high volumes.
"""
import duckdb
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "../data/claims.db")

# Drugs that should rarely originate from certain specialties
MISMATCH_RULES = {
    "Alprazolam":               ["Oncology", "Cardiology", "Pulmonology", "Gastroenterology"],
    "Amphetamine Salt Combo":   ["Oncology", "Cardiology", "Rheumatology", "Gastroenterology"],
    "Oxycodone Hcl":            ["Oncology", "Endocrinology", "Rheumatology"],
    "Buprenorphine-Naloxone":   ["Oncology", "Cardiology", "Endocrinology"],
    "Metformin Hcl":            ["Oncology", "Neurology", "Pulmonology"],
    "Lisinopril":               ["Oncology", "Psychiatry", "Neurology"],
    "Hydrocodone-Acetaminophen":["Oncology", "Endocrinology", "Gastroenterology"],
}

def run_specialty_mismatch(volume_percentile: float = 0.90) -> str:
    con = duckdb.connect(DB_PATH, read_only=True)

    all_flagged = []

    for drug, mismatched_specs in MISMATCH_RULES.items():
        spec_list = ", ".join(f"'{s}'" for s in mismatched_specs)

        rows = con.execute(f"""
            WITH drug_rows AS (
                SELECT
                    Prscrbr_NPI,
                    Prscrbr_Last_Org_Name  AS last_name,
                    Prscrbr_First_Name     AS first_name,
                    Prscrbr_State_Abrvtn   AS state,
                    Prscrbr_Type           AS specialty,
                    Gnrc_Name              AS drug,
                    Tot_Clms               AS total_claims,
                    Tot_Drug_Cst           AS total_cost
                FROM claims
                WHERE Gnrc_Name = '{drug}'
                  AND Prscrbr_Type IN ({spec_list})
            ),
            threshold AS (
                SELECT PERCENTILE_CONT({volume_percentile})
                       WITHIN GROUP (ORDER BY Tot_Clms) AS p90_claims
                FROM claims
                WHERE Gnrc_Name = '{drug}'
            )
            SELECT d.*, t.p90_claims,
                   ROUND(d.total_claims::FLOAT / NULLIF(t.p90_claims, 0), 2) AS volume_ratio
            FROM drug_rows d, threshold t
            WHERE d.total_claims > t.p90_claims
            ORDER BY d.total_claims DESC
            LIMIT 20
        """).fetchdf()

        if not rows.empty:
            all_flagged.extend(rows.to_dict(orient="records"))

    con.close()

    if not all_flagged:
        return json.dumps({"finding": "SPECIALTY_MISMATCH",
                           "flagged_count": 0, "records": []})

    return json.dumps({
        "finding": "SPECIALTY_MISMATCH",
        "description": (
            "Prescribers writing high volumes of drugs that are inconsistent with "
            "their declared specialty. A prescriber in the top 10% of volume for a drug "
            "their specialty rarely prescribes warrants credential and legitimacy review. "
            "This can indicate specialty misclassification, upcoding, or surrogate prescribing."
        ),
        "flagged_count": len(all_flagged),
        "records": all_flagged
    }, indent=2, default=str)


if __name__ == "__main__":
    print(run_specialty_mismatch())
