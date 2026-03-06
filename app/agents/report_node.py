"""
Agent Node – Generate the final EDI Implementation Guide report.

This node receives the analyses from all three parallel agents
and synthesizes them into a single, publication-ready EDI
Implementation Guide in the format defined by
app/static/sample_850_guide.md.

The report is generated in **two passes** to stay within model
output-token limits and to respect Groq free-tier rate limits:

  Pass 1 → Sections 1-6  (structure & segments)
     ↓  (rate-limit sleep)
  Pass 2 → Sections 7-11 + Appendices  (mapping logic & rules)

The two parts are then stitched together and saved as a single
Markdown file.
"""

import os
import time
from datetime import datetime
from typing import Dict, Any

from state import AgentState
from core.llm import get_llm, invoke_llm_safe
from templates.report_prompts import (
    REPORT_SYSTEM,
    REPORT_USER_PART1,
    REPORT_USER_PART2,
)
from utils.chunk_handler import chunk_text

# Seconds to sleep between the two report passes (rate-limit guard)
INTER_PASS_DELAY = 15


def _summarise_map_analysis(llm, map_analysis_combined: str) -> str:
    """If the map analysis is very large, summarise it first."""
    summary_prompt = (
        "You are an expert EDI mapping analyst. "
        "Consolidate the following mapping-analysis chunks into a single, "
        "concise mapping summary.  Keep ALL field-level details, "
        "transformation rules, constants, loop structures, and conditions. "
        "Present the result as a single Markdown table with columns: "
        "| Source Field | Target Field | Transformation | Mapping Type | Notes |\n\n"
        + map_analysis_combined
    )
    return invoke_llm_safe(
        llm,
        "You are a data integration expert. Summarise mapping rules concisely.",
        summary_prompt,
    )


def report_node(state: AgentState) -> Dict[str, Any]:
    """LangGraph node: synthesise analyses into an EDI Implementation Guide."""
    print("\n📝 [Report Generation Agent] Synthesising EDI Implementation Guide …")

    input_analysis = state.get("input_analysis", "")
    output_analysis = state.get("output_analysis", "")
    map_analysis_chunks: list = state.get("map_analysis", [])

    # Combine all map-analysis chunks into one block
    map_analysis_combined = "\n\n---\n\n".join(map_analysis_chunks)

    # Check if we actually have content to work with
    if not any([input_analysis, output_analysis, map_analysis_combined]):
        msg = "No analysis data available — cannot generate report."
        print(f"  ❌ {msg}")
        return {"final_report": "", "final_report_path": "", "errors": [msg]}

    # Prepare substitution values
    generated_date = datetime.now().strftime("%B %d, %Y")
    input_text = input_analysis or "_Not provided._"
    output_text = output_analysis or "_Not provided._"
    map_text = map_analysis_combined or "_Not provided._"

    llm = get_llm()

    # If map analysis is too large, pre-summarise it
    if len(map_text) > 12_000:
        print("  📦 Map analysis is large – summarising first …")
        try:
            map_text = _summarise_map_analysis(llm, map_text)
            time.sleep(INTER_PASS_DELAY)
        except Exception as exc:
            print(f"  ⚠  Map summarisation failed ({exc}), using raw text.")

    # ─── Pass 1: Sections 1-6 ──────────────────────────────────────
    print("  🔨 Pass 1/2 — Generating Sections 1-6 …")
    prompt_part1 = REPORT_USER_PART1.format(
        generated_date=generated_date,
        input_analysis=input_text,
        output_analysis=output_text,
        map_analysis=map_text,
    )
    print(f"     📏 Prompt length: ~{len(prompt_part1)} chars")

    try:
        part1_md = invoke_llm_safe(llm, REPORT_SYSTEM, prompt_part1)
        print("  ✅ Pass 1 complete — Sections 1-6 generated.")
    except Exception as exc:
        err = f"Report Pass 1 failed: {exc}"
        print(f"  ❌ {err}")
        return {"final_report": "", "final_report_path": "", "errors": [err]}

    # ─── Rate-limit sleep ───────────────────────────────────────────
    print(f"  💤 Sleeping {INTER_PASS_DELAY}s between passes (rate-limit guard) …")
    time.sleep(INTER_PASS_DELAY)

    # ─── Pass 2: Sections 7-11 + Appendices ─────────────────────────
    print("  🔨 Pass 2/2 — Generating Sections 7-11 + Appendices …")
    prompt_part2 = REPORT_USER_PART2.format(
        input_analysis=input_text,
        map_analysis=map_text,
    )
    print(f"     📏 Prompt length: ~{len(prompt_part2)} chars")

    try:
        part2_md = invoke_llm_safe(llm, REPORT_SYSTEM, prompt_part2)
        print("  ✅ Pass 2 complete — Sections 7-11 + Appendices generated.")
    except Exception as exc:
        err = f"Report Pass 2 failed: {exc}"
        print(f"  ❌ {err}")
        # Save at least Part 1
        return {
            "final_report": part1_md,
            "final_report_path": "",
            "errors": [err],
        }

    # ─── Stitch together ────────────────────────────────────────────
    report_md = part1_md.rstrip() + "\n\n---\n\n" + part2_md.lstrip()

    # ── Save the report ─────────────────────────────────────────────
    reports_dir = os.path.join(os.getcwd(), "reports")
    os.makedirs(reports_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"mapping_guide_{timestamp}.md"
    filepath = os.path.join(reports_dir, filename)

    with open(filepath, "w", encoding="utf-8") as fh:
        fh.write(report_md)

    print(f"  💾 Report saved to: {filepath}")
    print("  ✅ EDI Implementation Guide generation complete.")

    return {
        "final_report": report_md,
        "final_report_path": filepath,
        "errors": [],
    }
