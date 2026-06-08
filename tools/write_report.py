"""
Tool 7: write_report
Takes all findings from the agent's analysis run and writes
a structured markdown investigation report to the reports/ folder.
This is the agent's final action — called once all detection tools have run.
"""
import json
import os
from datetime import datetime

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "../reports")

def write_report(findings: list[dict], summary_narrative: str) -> str:
    """
    findings: list of dicts, each with keys:
        - finding (str): finding type label
        - flagged_count (int)
        - description (str)
        - records (list of dicts)
    summary_narrative: agent-written paragraph summarizing the overall analysis
    """
    os.makedirs(REPORTS_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    filename = f"anomaly_report_{timestamp}.md"
    filepath = os.path.join(REPORTS_DIR, filename)

    total_flagged = sum(f.get("flagged_count", 0) for f in findings)

    lines = []
    lines.append("# Medicare Part D Claims — Anomaly Investigation Report")
    lines.append(f"\n**Generated:** {datetime.now().strftime('%B %d, %Y %H:%M')}")
    lines.append(f"**Data source:** CMS Medicare Part D Prescribers by Provider and Drug")
    lines.append(f"**Agent:** Claude (Anthropic) via tool-use API")
    lines.append(f"**Total flags raised:** {total_flagged}")
    lines.append("\n---\n")

    lines.append("## Executive Summary\n")
    lines.append(summary_narrative)
    lines.append("\n---\n")

    lines.append("## Finding Summary\n")
    lines.append("| Finding Type | Records Flagged | Risk Level |")
    lines.append("|---|---|---|")

    risk_map = {
        "PRESCRIBER_VOLUME_OUTLIER": "🔴 High",
        "DAW_COST_ANOMALY":          "🟠 Medium-High",
        "DUPLICATE_PRESCRIBER":      "🔴 High",
        "SPECIALTY_MISMATCH":        "🟡 Medium",
        "COST_OUTLIER":              "🟠 Medium-High",
    }
    for f in findings:
        ftype = f.get("finding", "UNKNOWN")
        count = f.get("flagged_count", 0)
        risk  = risk_map.get(ftype, "🟡 Medium")
        lines.append(f"| {ftype} | {count} | {risk} |")

    lines.append("\n---\n")

    for f in findings:
        ftype = f.get("finding", "UNKNOWN")
        count = f.get("flagged_count", 0)
        desc  = f.get("description", "")
        records = f.get("records", [])

        lines.append(f"## {ftype.replace('_', ' ').title()}")
        lines.append(f"\n**Records flagged:** {count}")
        lines.append(f"\n**Description:** {desc}\n")

        if records:
            lines.append("**Top flagged records:**\n")
            sample = records[:8]
            # Build table from first record's keys
            keys = [k for k in sample[0].keys()
                    if k not in ("q1","q3","iqr","upper_fence","p90_claims")]
            lines.append("| " + " | ".join(str(k) for k in keys) + " |")
            lines.append("| " + " | ".join(["---"] * len(keys)) + " |")
            for rec in sample:
                row_vals = []
                for k in keys:
                    val = rec.get(k, "")
                    if isinstance(val, float):
                        val = f"{val:,.2f}"
                    row_vals.append(str(val))
                lines.append("| " + " | ".join(row_vals) + " |")
            lines.append("")

        lines.append("---\n")

    lines.append("## Methodology Notes\n")
    lines.append("- **Volume outlier:** Z-score ≥ 3.0 SD above specialty mean for controlled substances")
    lines.append("- **Cost anomaly:** Cost-per-claim > 3× drug median (brand drugs only)")
    lines.append("- **Duplicate prescriber:** Identical name + city, multiple NPIs")
    lines.append("- **Specialty mismatch:** Top-decile volume for drugs rarely prescribed by that specialty")
    lines.append("- **Cost outlier:** Cost-per-claim > Q3 + 5× IQR (robust to right-skewed distributions)")
    lines.append("\n*This report is generated for investigative triage purposes.*")
    lines.append("*All flagged records require human review before any compliance action.*")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return json.dumps({
        "status": "report_written",
        "filename": filename,
        "filepath": filepath,
        "total_flags": total_flagged,
        "findings_included": [f.get("finding") for f in findings]
    }, indent=2)


if __name__ == "__main__":
    # Quick smoke test
    test_findings = [{
        "finding": "PRESCRIBER_VOLUME_OUTLIER",
        "flagged_count": 3,
        "description": "Test description.",
        "records": [{"Prscrbr_NPI": "1234567890", "drug": "Oxycodone Hcl",
                      "total_claims": 50000, "z_score": 8.4}]
    }]
    print(write_report(test_findings, "Test narrative summary."))
