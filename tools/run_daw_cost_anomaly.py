"""
Tool 3: run_daw_cost_anomaly
Flags brand-name drugs billed at cost-per-claim ratios dramatically
higher than the population median for that drug.
Signals: DAW code abuse, NDC substitution fraud, billing errors.
Method: flag rows where cost-per-claim > 3x median for same drug.
"""
import duckdb
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "../data/claims.db")

def run_daw_cost_anomaly(cost_ratio_threshold: float = 3.0) -> str:
    con = duckdb.connect(DB_PATH, read_only=True)

    results = con.execute(f"""
        WITH cost_per_claim AS (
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
                ROUND(Tot_Drug_Cst / NULLIF(Tot_Clms, 0), 4) AS cost_per_claim
            FROM claims
            WHERE Tot_Clms > 0
              AND Brnd_Name IS NOT NULL
              AND Brnd_Name != ''
        ),
        medians AS (
            SELECT
                Gnrc_Name                              AS generic_name,
                MEDIAN(Tot_Drug_Cst / NULLIF(Tot_Clms, 0)) AS median_cost_per_claim
            FROM claims
            WHERE Tot_Clms > 0
            GROUP BY Gnrc_Name
            HAVING COUNT(*) >= 10
        ),
        flagged AS (
            SELECT
                c.*,
                m.median_cost_per_claim,
                ROUND(c.cost_per_claim / NULLIF(m.median_cost_per_claim, 0), 2) AS cost_ratio
            FROM cost_per_claim c
            JOIN medians m ON c.generic_name = m.generic_name
            WHERE c.cost_per_claim > m.median_cost_per_claim * {cost_ratio_threshold}
        )
        SELECT * FROM flagged
        ORDER BY cost_ratio DESC
        LIMIT 50
    """).fetchdf()

    con.close()

    if results.empty:
        return json.dumps({"finding": "DAW_COST_ANOMALY",
                           "flagged_count": 0, "records": []})

    return json.dumps({
        "finding": "DAW_COST_ANOMALY",
        "description": (
            f"Brand-name drugs billed at >{cost_ratio_threshold}x the median "
            f"cost-per-claim for that drug. Possible causes: DAW code manipulation "
            f"(billing brand when generic dispensed), NDC substitution, or billing errors. "
            f"High-cost-ratio rows should be cross-referenced against DAW codes."
        ),
        "cost_ratio_threshold": cost_ratio_threshold,
        "flagged_count": len(results),
        "records": results.to_dict(orient="records")
    }, indent=2, default=str)


if __name__ == "__main__":
    print(run_daw_cost_anomaly())
