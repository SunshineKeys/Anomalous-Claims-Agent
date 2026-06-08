"""
Tool 4: run_duplicate_prescriber
Flags prescribers who appear to be the same person operating under
multiple NPIs — same first name, last name, and city.
Splitting claims across NPIs can be used to stay under audit thresholds.
"""
import duckdb
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "../data/claims.db")

def run_duplicate_prescriber() -> str:
    con = duckdb.connect(DB_PATH, read_only=True)

    # Find groups sharing name+city, count distinct NPIs in that group
    duplicates = con.execute("""
        WITH identity_groups AS (
            SELECT
                LOWER(TRIM(Prscrbr_Last_Org_Name))  AS last_name,
                LOWER(TRIM(Prscrbr_First_Name))     AS first_name,
                LOWER(TRIM(Prscrbr_City))            AS city,
                COUNT(DISTINCT Prscrbr_NPI)          AS npi_count,
                ARRAY_AGG(DISTINCT CAST(Prscrbr_NPI AS VARCHAR)) AS npi_list,
                ARRAY_AGG(DISTINCT Prscrbr_State_Abrvtn) AS states,
                ARRAY_AGG(DISTINCT Prscrbr_Type)     AS specialties
            FROM claims
            GROUP BY 1, 2, 3
            HAVING COUNT(DISTINCT Prscrbr_NPI) > 1
        ),
        with_claim_totals AS (
            SELECT
                g.last_name, g.first_name, g.city,
                g.npi_count, g.npi_list, g.states, g.specialties,
                SUM(c.Tot_Clms)    AS combined_claims,
                ROUND(SUM(c.Tot_Drug_Cst), 2) AS combined_cost
            FROM identity_groups g
            JOIN claims c
              ON LOWER(TRIM(c.Prscrbr_Last_Org_Name)) = g.last_name
             AND LOWER(TRIM(c.Prscrbr_First_Name))    = g.first_name
             AND LOWER(TRIM(c.Prscrbr_City))           = g.city
            GROUP BY g.last_name, g.first_name, g.city,
                     g.npi_count, g.npi_list, g.states, g.specialties
        )
        SELECT * FROM with_claim_totals
        ORDER BY npi_count DESC, combined_claims DESC
        LIMIT 40
    """).fetchdf()

    con.close()

    if duplicates.empty:
        return json.dumps({"finding": "DUPLICATE_PRESCRIBER",
                           "flagged_count": 0, "records": []})

    # Convert list columns to readable strings
    for col in ["npi_list", "states", "specialties"]:
        if col in duplicates.columns:
            duplicates[col] = duplicates[col].apply(
                lambda x: ", ".join(sorted(set(x))) if isinstance(x, list) else str(x)
            )

    return json.dumps({
        "finding": "DUPLICATE_PRESCRIBER",
        "description": (
            "Prescribers sharing identical first name, last name, and city "
            "but registered under multiple NPIs. Splitting claim volume across "
            "NPIs is a known tactic to avoid single-provider audit thresholds. "
            "Each flagged identity group warrants NPI validation."
        ),
        "flagged_groups": len(duplicates),
        "records": duplicates.to_dict(orient="records")
    }, indent=2, default=str)


if __name__ == "__main__":
    print(run_duplicate_prescriber())
