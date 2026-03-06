"""
Agent Node – Analyse the MAPPING specification file.

This file is typically the largest, so we:
  1. Chunk it into manageable pieces.
  2. Send each chunk to the LLM one-by-one with a sleep in between
     to stay inside Groq's free-tier rate limits.
  3. Append each chunk result into `map_analysis` (uses operator.add
     via the Annotated state field).

The extraction focuses on source→target field mappings with
transformation types (Constant, Copy, Function, Loop Mapping,
Aggregation), loop/repeat structures, conditional logic,
constants/defaults, and dependencies – the data needed to
produce sections 5, 7, 8, and 9 of the EDI Implementation Guide.
"""

import time
from typing import Dict, Any
from state import AgentState
from core.llm import get_llm, invoke_llm_safe
from templates.report_prompts import MAP_FILE_SYSTEM, MAP_FILE_USER
from utils.chunk_handler import chunk_text

# Seconds to sleep between chunk calls to respect Groq rate limits
INTER_CHUNK_DELAY = 5


def analyze_map_node(state: AgentState) -> Dict[str, Any]:
    """LangGraph node: analyse the mapping specification (with chunking)."""
    print("\n🔍 [Map File Agent] Starting analysis …")
    content = state.get("map_content", "")

    if not content:
        print("  ⚠  No map content found – skipping.")
        return {"map_analysis": [], "errors": []}

    # Smaller chunk size because the map prompt itself is larger
    chunks = chunk_text(content, chunk_size=3000, chunk_overlap=300)
    total = len(chunks)
    print(f"  📦 Document split into {total} chunk(s).")

    llm = get_llm()  # uses llama-3.1-8b-instant by default

    analyzed: list[str] = []
    errors: list[str] = []

    for idx, chunk in enumerate(chunks):
        prompt = MAP_FILE_USER.format(
            chunk_idx=idx + 1,
            total_chunks=total,
            content=chunk,
        )
        print(f"  📄 Processing chunk {idx + 1}/{total} …")
        try:
            result = invoke_llm_safe(llm, MAP_FILE_SYSTEM, prompt)
            analyzed.append(result)
        except Exception as exc:
            err = f"Map Agent chunk {idx + 1} failed: {exc}"
            print(f"  ❌ {err}")
            errors.append(err)

        # Throttle between chunks to avoid 429s
        if idx < total - 1:
            print(f"  💤 Sleeping {INTER_CHUNK_DELAY}s (rate-limit guard) …")
            time.sleep(INTER_CHUNK_DELAY)

    print(f"  ✅ Map file analysis complete – {len(analyzed)} chunk(s) processed.")
    return {"map_analysis": analyzed, "errors": errors}
