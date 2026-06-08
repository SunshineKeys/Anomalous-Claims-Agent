"""
Tool 1: load_claims
Connects to the DuckDB database and returns a summary of what's loaded.
The agent calls this first to orient itself before running any analysis.
"""
import duckdb
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "../data/claims.db")

def load_claims() -> str:
    con = duckdb.connect(DB_PATH, read_only=True)
    stats = con.execute("""
        SELECT
            COUNT(*)                        AS total_rows,
            COUNT(DISTINCT Prscrbr_NPI)     AS unique_prescribers,
            COUNT(DISTINCT Gnrc_Name)       AS unique_drugs,
            COUNT(DISTINCT Prscrbr_State_Abrvtn) AS states_covered,
            COUNT(DISTINCT Prscrbr_Type)    AS specialties,
            ROUND(SUM(Tot_Clms), 0)         AS total_claims,
            ROUND(SUM(Tot_Drug_Cst), 2)     AS total_drug_cost_usd,
            ROUND(AVG(Tot_Drug_Cst), 2)     AS avg_cost_per_row
        FROM claims
    """).fetchdf()

    top_drugs = con.execute("""
        SELECT Gnrc_Name, SUM(Tot_Clms) AS total_claims
        FROM claims
        GROUP BY Gnrc_Name
        ORDER BY total_claims DESC
        LIMIT 8
    """).fetchdf()

    top_specs = con.execute("""
        SELECT Prscrbr_Type, COUNT(DISTINCT Prscrbr_NPI) AS prescribers
        FROM claims
        GROUP BY Prscrbr_Type
        ORDER BY prescribers DESC
        LIMIT 8
    """).fetchdf()

    con.close()

    result = {
        "status": "loaded",
        "summary": stats.to_dict(orient="records")[0],
        "top_drugs_by_claims": top_drugs.to_dict(orient="records"),
        "top_specialties_by_prescriber_count": top_specs.to_dict(orient="records"),
        "available_tools": [
            "run_prescriber_volume_outliers",
            "run_daw_cost_anomaly",
            "run_duplicate_prescriber",
            "run_specialty_mismatch",
            "run_cost_outlier",
            "write_report"
        ]
    }
    return json.dumps(result, indent=2)


if __name__ == "__main__":
    print(load_claims())
