"""
Healthcare Claims Anomaly Agent
================================
An AI agent that autonomously analyzes Medicare Part D claims data,
decides which anomaly detection tools to run, interprets the results,
and writes a structured investigation report — with no human in the loop.

Built by: SunshineKeys
Data:     CMS Medicare Part D Prescribers by Provider and Drug (schema)
Model:    Claude via Anthropic tool-use API
"""

import anthropic
import json
import os
import sys

# ── Tool imports ──────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))
from tools.load_claims                    import load_claims
from tools.run_prescriber_volume_outliers import run_prescriber_volume_outliers
from tools.run_daw_cost_anomaly           import run_daw_cost_anomaly
from tools.run_duplicate_prescriber       import run_duplicate_prescriber
from tools.run_specialty_mismatch         import run_specialty_mismatch
from tools.run_cost_outlier               import run_cost_outlier
from tools.write_report                   import write_report

# ── Anthropic client ──────────────────────────────────────────────
client = anthropic.Anthropic(
    api_key=os.environ.get("ANTHROPIC_API_KEY")
)
MODEL = "claude-sonnet-4-6"

# ── Tool schema definitions ───────────────────────────────────────
# These tell Claude what tools exist and what arguments they take.
# Claude reads these and decides on its own which ones to call.

TOOL_DEFINITIONS = [
    {
        "name": "load_claims",
        "description": (
            "Connect to the claims database and return a summary of the dataset: "
            "row count, unique prescribers, drugs, states, specialties, total claims, "
            "and total drug cost. Always call this first to orient yourself."
        ),
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "run_prescriber_volume_outliers",
        "description": (
            "Flag prescribers writing statistically abnormal claim volumes for "
            "controlled substances (opioids, benzos, stimulants). Uses z-score "
            "per drug within specialty. Returns flagged records with z-scores."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "z_threshold": {
                    "type": "number",
                    "description": "Z-score threshold to flag. Default 3.0 (3 std deviations above mean).",
                    "default": 3.0
                }
            },
            "required": []
        }
    },
    {
        "name": "run_daw_cost_anomaly",
        "description": (
            "Flag brand-name drugs billed at cost-per-claim ratios dramatically "
            "higher than the population median for that drug. Signals DAW code "
            "abuse, NDC substitution fraud, or billing errors."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "cost_ratio_threshold": {
                    "type": "number",
                    "description": "Flag rows where cost-per-claim exceeds this multiple of the drug median. Default 3.0.",
                    "default": 3.0
                }
            },
            "required": []
        }
    },
    {
        "name": "run_duplicate_prescriber",
        "description": (
            "Flag prescribers who appear to be the same person operating under "
            "multiple NPIs — same first name, last name, and city. Splitting "
            "claims across NPIs can be used to avoid audit thresholds."
        ),
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "run_specialty_mismatch",
        "description": (
            "Flag prescribers writing high volumes of drugs inconsistent with "
            "their declared specialty. Example: oncologist as top prescriber of "
            "benzodiazepines. Returns prescribers in top 10th percentile for "
            "drugs their specialty rarely prescribes."
        ),
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "run_cost_outlier",
        "description": (
            "Flag rows with extreme total drug cost relative to claim count using "
            "IQR-based outlier detection. More robust than z-score for skewed "
            "cost distributions. Catches billing errors, unbundling, and upcoding."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "iqr_multiplier": {
                    "type": "number",
                    "description": "Flag rows where cost-per-claim exceeds Q3 + (this value * IQR). Default 5.0.",
                    "default": 5.0
                }
            },
            "required": []
        }
    },
    {
        "name": "write_report",
        "description": (
            "Write the final investigation report as a structured markdown file. "
            "Call this LAST, after all detection tools have run. Pass the complete "
            "list of findings and a summary narrative you write yourself."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "findings": {
                    "type": "array",
                    "description": "List of finding dicts from each detection tool (include the full JSON output).",
                    "items": {"type": "object"}
                },
                "summary_narrative": {
                    "type": "string",
                    "description": (
                        "A 3-5 sentence plain-English summary of the analysis: "
                        "what was analyzed, what patterns were found, and what "
                        "the most significant flags are. Written for a compliance audience."
                    )
                }
            },
            "required": ["findings", "summary_narrative"]
        }
    }
]

# ── Tool dispatcher ───────────────────────────────────────────────
# When Claude decides to call a tool, this function runs it.

def dispatch_tool(tool_name: str, tool_input: dict) -> str:
    if tool_name == "load_claims":
        return load_claims()
    elif tool_name == "run_prescriber_volume_outliers":
        return run_prescriber_volume_outliers(**tool_input)
    elif tool_name == "run_daw_cost_anomaly":
        return run_daw_cost_anomaly(**tool_input)
    elif tool_name == "run_duplicate_prescriber":
        return run_duplicate_prescriber()
    elif tool_name == "run_specialty_mismatch":
        return run_specialty_mismatch()
    elif tool_name == "run_cost_outlier":
        return run_cost_outlier(**tool_input)
    elif tool_name == "write_report":
        return write_report(
            findings=tool_input["findings"],
            summary_narrative=tool_input["summary_narrative"]
        )
    else:
        return json.dumps({"error": f"Unknown tool: {tool_name}"})

# ── Agent system prompt ───────────────────────────────────────────

SYSTEM_PROMPT = """You are a healthcare claims fraud, waste, and abuse (FWA) detection agent.

Your job is to autonomously analyze Medicare Part D pharmacy claims data and produce
a professional investigation report flagging anomalies that warrant human review.

WORKFLOW:
1. Call load_claims first to understand the dataset
2. Run ALL detection tools — every tool catches different fraud patterns
3. After all tools have run, call write_report with your findings and a summary narrative
4. You are done when write_report completes

IMPORTANT RULES:
- Never skip a detection tool — each catches different fraud typologies
- Your summary_narrative in write_report should be written for a compliance audience
- Findings are for investigative TRIAGE only — always note that human review is required
- You may adjust thresholds (z_threshold, cost_ratio_threshold, iqr_multiplier) if you
  want a tighter or broader net — use your judgment based on what load_claims returns
- Be systematic and thorough
"""

# ── Main agent loop ───────────────────────────────────────────────

def run_agent(goal: str = None) -> str:
    if goal is None:
        goal = (
            "Analyze the Medicare Part D claims database for fraud, waste, and abuse. "
            "Run all available anomaly detection tools, interpret the findings, "
            "and produce a complete investigation report."
        )

    print("\n" + "="*60)
    print("  HEALTHCARE CLAIMS ANOMALY AGENT")
    print("="*60)
    print(f"\nGoal: {goal}\n")

    messages = [{"role": "user", "content": goal}]
    step = 0
    all_findings = []

    while True:
        step += 1
        print(f"── Step {step}: Calling Claude ──────────────────────────")

        response = client.messages.create(
            model=MODEL,
            max_tokens=8192,
            system=SYSTEM_PROMPT,
            tools=TOOL_DEFINITIONS,
            messages=messages
        )

        print(f"   Stop reason: {response.stop_reason}")

        # Collect any text Claude produces (thinking out loud)
        for block in response.content:
            if block.type == "text" and block.text.strip():
                print(f"\n   Agent reasoning:\n   {block.text.strip()}\n")

        # If Claude is done, exit loop
        if response.stop_reason == "end_turn":
            print("\n✓ Agent decided it is done.\n")
            break

        # If Claude wants to use tools, run them
        if response.stop_reason == "tool_use":
            tool_results = []

            for block in response.content:
                if block.type == "tool_use":
                    tool_name  = block.name
                    tool_input = block.input
                    tool_id    = block.id

                    print(f"\n   → Calling tool: {tool_name}")
                    if tool_input:
                        print(f"     with args:    {tool_input}")

                    result_str = dispatch_tool(tool_name, tool_input)
                    result     = json.loads(result_str)
                    if "records" in result and len(result.get("records", [])) > 5:
                        result["records"] = result["records"][:5]
                        result["note"] = "trimmed to top 5 for context efficiency"
                        result_str = json.dumps(result)

                    # Capture findings for context
                    if "flagged_count" in result:
                        print(f"     ✓ Result:      {result['flagged_count']} records flagged")
                        all_findings.append(result)
                    elif result.get("status") == "report_written":
                        print(f"\n{'='*60}")
                        print(f"  REPORT WRITTEN: {result['filename']}")
                        print(f"  Total flags:    {result['total_flags']}")
                        print(f"{'='*60}\n")
                    elif result.get("status") == "loaded":
                        s = result["summary"]
                        print(f"     ✓ Result:      {s['total_rows']:,} rows loaded")

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": tool_id,
                        "content": result_str
                    })

            # Add Claude's response and tool results to conversation history
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user",      "content": tool_results})

        else:
            # Unexpected stop reason
            print(f"Unexpected stop reason: {response.stop_reason}")
            break

    return "Agent run complete."


if __name__ == "__main__":
    run_agent()
