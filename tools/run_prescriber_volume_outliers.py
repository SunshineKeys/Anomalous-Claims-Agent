"""
Tool 2: run_prescriber_volume_outliers
Flags prescribers writing statistically abnormal claim volumes
for controlled substances (opioids, benzos, stimulants).
Method: z-score per drug within specialty. Flag anything >= 3 standard deviations above mean.
"""
import duckdb
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "../data/claims.db")

CONTROLLED_SUBSTANCES = [
    "Oxycodone Hcl",
    "Hydrocodone-Acetaminophen",
    "Alprazolam",
    "Buprenorphine-Naloxone",
    "Amphetamine Salt Combo",
    "Pregabalin",
    "Gabapentin",
]

def run_prescriber_volume_outliers(z_threshold: float = 3.0) -> str:
    con = duckdb.connect(DB_PATH, read_only=True)

    drug_list = ", ".join(f"'{d}'" for d in CONTROLLED_SUBSTANCES)

    # Compute z-score per drug per specialty, flag outliers
    results = con.execute(f"""
        WITH controlled AS (
            SELECT
                Prscrbr_NPI,
                Prscrbr_Last_Org_Name  AS last_name,
                Prscrbr_First_Name     AS first_name,
                Prscrbr_City           AS city,
                Prscrbr_State_Abrvtn   AS state,
                Prscrbr_Type           AS specialty,
                Gnrc_Name              AS drug,
                Tot_Clms               AS total_claims,
                Tot_Benes              AS total_patients,
                Tot_Drug_Cst           AS total_cost
            FROM claims
            WHERE Gnrc_Name IN ({drug_list})
        ),
        stats AS (
            SELECT
                drug,
                specialty,
                AVG(total_claims)  AS mean_claims,
                STDDEV(total_claims) AS std_claims
            FROM controlled
            GROUP BY drug, specialty
            HAVING COUNT(*) >= 5
        ),
        scored AS (
            SELECT
                c.*,
                s.mean_claims,
                s.std_claims,
                CASE
                    WHEN s.std_claims > 0
                    THEN ROUND((c.total_claims - s.mean_claims) / s.std_claims, 2)
                    ELSE 0
                END AS z_score
            FROM controlled c
            JOIN stats s ON c.drug = s.drug AND c.specialty = s.specialty
        )
        SELECT *
        FROM scored
        WHERE z_score >= {z_threshold}
        ORDER BY z_score DESC
        LIMIT 50
    """).fetchdf()

    con.close()

    if results.empty:
        return json.dumps({"finding": "PRESCRIBER_VOLUME_OUTLIER",
                           "flagged_count": 0, "records": []})

    flagged = results.to_dict(orient="records")

    return json.dumps({
        "finding": "PRESCRIBER_VOLUME_OUTLIER",
        "description": (
            f"Prescribers with z-score >= {z_threshold} standard deviations above "
            f"specialty mean for controlled substances. High z-scores indicate "
            f"prescribing volume inconsistent with peers — a primary FWA signal."
        ),
        "z_threshold_used": z_threshold,
        "flagged_count": len(flagged),
        "records": flagged
    }, indent=2, default=str)


if __name__ == "__main__":
    print(run_prescriber_volume_outliers())
