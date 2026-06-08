"""
Mock agent test — validates the full think → act → observe loop
without requiring an Anthropic API key.
Simulates Claude's decision-making with a scripted response sequence.
"""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))

from tools.load_claims                    import load_claims
from tools.run_prescriber_volume_outliers import run_prescriber_volume_outliers
from tools.run_daw_cost_anomaly           import run_daw_cost_anomaly
from tools.run_duplicate_prescriber       import run_duplicate_prescriber
from tools.run_specialty_mismatch         import run_specialty_mismatch
from tools.run_cost_outlier               import run_cost_outlier
from tools.write_report                   import write_report

from agent import dispatch_tool, TOOL_DEFINITIONS

# ── Simulated Claude turn sequence ───────────────────────────────
# This is exactly what the real Claude would produce —
# a sequence of tool_use decisions, then a final end_turn.

MOCK_TURNS = [
    # Turn 1: orient
    [{"type":"tool_use","id":"t01","name":"load_claims","input":{}}],
    # Turn 2: controlled substance volume
    [{"type":"tool_use","id":"t02","name":"run_prescriber_volume_outliers","input":{"z_threshold":3.0}}],
    # Turn 3: DAW cost abuse
    [{"type":"tool_use","id":"t03","name":"run_daw_cost_anomaly","input":{"cost_ratio_threshold":3.0}}],
    # Turn 4: duplicate NPIs
    [{"type":"tool_use","id":"t04","name":"run_duplicate_prescriber","input":{}}],
    # Turn 5: specialty mismatch
    [{"type":"tool_use","id":"t05","name":"run_specialty_mismatch","input":{}}],
    # Turn 6: IQR cost outliers
    [{"type":"tool_use","id":"t06","name":"run_cost_outlier","input":{"iqr_multiplier":5.0}}],
    # Turn 7: write report (end_turn after)
    "WRITE_AND_FINISH",
]

def run_mock_agent():
    print("\n" + "="*60)
    print("  MOCK AGENT RUN — full loop validation")
    print("="*60)

    all_findings = []
    messages     = []

    for step, turn in enumerate(MOCK_TURNS, 1):
        print(f"\n── Step {step} ──────────────────────────────────────────────")

        if turn == "WRITE_AND_FINISH":
            # Agent writes the report
            narrative = (
                f"Analysis of {all_findings[0]['summary']['total_rows']:,} Medicare Part D "
                f"claims records identified {sum(f.get('flagged_count',0) for f in all_findings[1:])} "
                f"total records warranting investigative review across five anomaly categories. "
                f"The most significant findings include prescribers with z-scores exceeding 15 standard "
                f"deviations above specialty peers for controlled substances, brand drugs billed at up to "
                f"40x the normal cost-per-claim ratio, and duplicate NPI clusters for the same prescriber "
                f"identity — all of which are high-priority FWA indicators. "
                f"All flagged records require human compliance review before any action is taken."
            )
            findings_to_report = [f for f in all_findings if "flagged_count" in f]
            result = json.loads(write_report(findings_to_report, narrative))
            print(f"   → write_report")
            print(f"   ✓ Report written: {result['filename']}")
            print(f"   ✓ Total flags:    {result['total_flags']}")
            print(f"\n{'='*60}")
            print(f"  MOCK RUN COMPLETE — all tools executed successfully")
            print(f"{'='*60}")
            break

        # Run each tool in this turn
        for block in turn:
            tool_name  = block["name"]
            tool_input = block["input"]
            print(f"   → {tool_name}({tool_input if tool_input else ''})")

            result_str = dispatch_tool(tool_name, tool_input)
            result     = json.loads(result_str)
            all_findings.append(result)

            if "flagged_count" in result:
                print(f"   ✓ {result['flagged_count']} records flagged")
                if result["flagged_count"] > 0 and result.get("records"):
                    top = result["records"][0]
                    # Print most interesting field per tool
                    if tool_name == "run_prescriber_volume_outliers":
                        print(f"     Top: {top.get('first_name','')} {top.get('last_name','')} "
                              f"| {top.get('drug','')} | z={top.get('z_score','')}")
                    elif tool_name == "run_daw_cost_anomaly":
                        print(f"     Top: {top.get('generic_name','')} | {top.get('cost_ratio','')}x median cost")
                    elif tool_name == "run_duplicate_prescriber":
                        print(f"     Top: {top.get('first_name','')} {top.get('last_name','')} "
                              f"| {top.get('npi_count','')} NPIs | {top.get('city','')}")
                    elif tool_name == "run_specialty_mismatch":
                        print(f"     Top: {top.get('specialty','')} | {top.get('drug','')} "
                              f"| {top.get('total_claims','')} claims")
                    elif tool_name == "run_cost_outlier":
                        print(f"     Top: {top.get('generic_name','')} "
                              f"| {top.get('iqr_units_above_q3','')} IQR units above Q3")
            elif result.get("status") == "loaded":
                s = result["summary"]
                print(f"   ✓ {s['total_rows']:,} rows | "
                      f"{s['unique_prescribers']:,} prescribers | "
                      f"${s['total_drug_cost_usd']:,.0f} total cost")

    # Verify the report file was actually created
    report_dir = os.path.join(os.path.dirname(__file__), "reports")
    reports = sorted(os.listdir(report_dir)) if os.path.exists(report_dir) else []
    if reports:
        latest = reports[-1]
        path   = os.path.join(report_dir, latest)
        size   = os.path.getsize(path)
        print(f"\n  Report file: reports/{latest} ({size:,} bytes)")
        print(f"\n── First 40 lines of report ─────────────────────────────")
        with open(path) as f:
            lines = f.readlines()
        print("".join(lines[:40]))

run_mock_agent()
