"""
Agent Node – Analyse the INPUT schema file.

Reads `input_content` from the graph state, sends it to the LLM,
and writes the structured analysis back as `input_analysis`.

The extraction focuses on record types, field inventories,
hierarchy, delimiters, and business rules – the data needed
to produce sections 2 (Introduction) and 10 (Implementation Notes)
of the EDI Implementation Guide.
"""

from typing import Dict, Any
from state import AgentState
from core.llm import get_llm, invoke_llm_safe
from templates.report_prompts import INPUT_SCHEMA_SYSTEM, INPUT_SCHEMA_USER
from utils.chunk_handler import chunk_text


def analyze_input_node(state: AgentState) -> Dict[str, Any]:
    """LangGraph node: analyse the input schema."""
    print("\n🔍 [Input Schema Agent] Starting analysis …")
    content = state.get("input_content", "")

    if not content:
        print("  ⚠  No input content found – skipping.")
        return {"input_analysis": "_No input schema provided._", "errors": []}

    llm = get_llm()

    # If the file is very large, chunk it and analyse each piece
    chunks = chunk_text(content, chunk_size=5000)
    results: list[str] = []

    for idx, chunk in enumerate(chunks):
        prompt = INPUT_SCHEMA_USER.format(content=chunk)
        print(f"  📄 Processing chunk {idx + 1}/{len(chunks)} …")
        try:
            result = invoke_llm_safe(llm, INPUT_SCHEMA_SYSTEM, prompt)
            results.append(result)
        except Exception as exc:
            err = f"Input Agent chunk {idx + 1} failed: {exc}"
            print(f"  ❌ {err}")
            return {"input_analysis": "\n\n".join(results), "errors": [err]}

    combined = "\n\n".join(results)
    print("  ✅ Input schema analysis complete.")
    return {"input_analysis": combined, "errors": []}
