"""
Tool 6: run_cost_outlier
Flags rows with extreme total drug cost relative to claim count —
an IQR-based approach that is robust to skewed cost distributions.
Catches billing errors, unbundling, and upcoding that slip past
z-score detection because cost distributions are heavily right-skewed.
"""
import duckdb
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "../data/claims.db")

def run_cost_outlier(iqr_multiplier: float = 5.0) -> str:
    con = duckdb.connect(DB_PATH, read_only=True)

    results = con.execute(f"""
        WITH cpc AS (
            SELECT
                Prscrbr_NPI,
                Prscrbr_Last_Org_Name  AS last_name,
                Prscrbr_First_Name     AS first_name,
                Prscrbr_State_Abrvtn   AS state,
                Prscrbr_Type           AS specialty,
                Brnd_Name              AS brand_name,
                Gnrc_Name              AS generic_name,
                Tot_Clms               AS total_claims,
                Tot_Drug_Cst           AS total_cost,
                Tot_Benes              AS total_patients,
                ROUND(Tot_Drug_Cst / NULLIF(Tot_Clms, 0), 4) AS cost_per_claim
            FROM claims
            WHERE Tot_Clms > 0
        ),
        iqr_bounds AS (
            SELECT
                generic_name,
                PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY cost_per_claim) AS q1,
                PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY cost_per_claim) AS q3,
                PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY cost_per_claim)
                  - PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY cost_per_claim) AS iqr
            FROM cpc
            GROUP BY generic_name
            HAVING COUNT(*) >= 10
        ),
        flagged AS (
            SELECT
                c.*,
                b.q1, b.q3, b.iqr,
                ROUND(b.q3 + {iqr_multiplier} * b.iqr, 4) AS upper_fence,
                ROUND((c.cost_per_claim - b.q3) / NULLIF(b.iqr, 0), 2) AS iqr_units_above_q3
            FROM cpc c
            JOIN iqr_bounds b ON c.generic_name = b.generic_name
            WHERE c.cost_per_claim > b.q3 + {iqr_multiplier} * b.iqr
        )
        SELECT * FROM flagged
        ORDER BY iqr_units_above_q3 DESC
        LIMIT 50
    """).fetchdf()

    con.close()

    if results.empty:
        return json.dumps({"finding": "COST_OUTLIER",
                           "flagged_count": 0, "records": []})

    return json.dumps({
        "finding": "COST_OUTLIER",
        "description": (
            f"Rows where cost-per-claim exceeds Q3 + {iqr_multiplier}x IQR for that drug — "
            f"a robust outlier method for skewed cost distributions. "
            f"Possible causes: billing errors, unbundling, upcoding, or fraudulent "
            f"cost inflation. IQR-based detection catches extreme outliers that "
            f"z-score misses due to right-skew in drug cost data."
        ),
        "iqr_multiplier": iqr_multiplier,
        "flagged_count": len(results),
        "records": results.to_dict(orient="records")
    }, indent=2, default=str)


if __name__ == "__main__":
    print(run_cost_outlier())
