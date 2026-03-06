"""
Agent Node – Analyse the OUTPUT (target) schema file.

Reads `output_content` from the graph state, sends it to the LLM,
and writes the structured analysis back as `output_analysis`.

The extraction focuses on transaction-set metadata, segment hierarchy,
loop definitions, element-level specs, and validation rules – the data
needed to produce sections 1, 3, 4, 5, 6, and 8 of the
EDI Implementation Guide.
"""

from typing import Dict, Any
from state import AgentState
from core.llm import get_llm, invoke_llm_safe
from templates.report_prompts import OUTPUT_SCHEMA_SYSTEM, OUTPUT_SCHEMA_USER
from utils.chunk_handler import chunk_text


def analyze_output_node(state: AgentState) -> Dict[str, Any]:
    """LangGraph node: analyse the output schema."""
    print("\n🔍 [Output Schema Agent] Starting analysis …")
    content = state.get("output_content", "")

    if not content:
        print("  ⚠  No output content found – skipping.")
        return {"output_analysis": "_No output schema provided._", "errors": []}

    llm = get_llm()

    chunks = chunk_text(content, chunk_size=5000)
    results: list[str] = []

    for idx, chunk in enumerate(chunks):
        prompt = OUTPUT_SCHEMA_USER.format(content=chunk)
        print(f"  📄 Processing chunk {idx + 1}/{len(chunks)} …")
        try:
            result = invoke_llm_safe(llm, OUTPUT_SCHEMA_SYSTEM, prompt)
            results.append(result)
        except Exception as exc:
            err = f"Output Agent chunk {idx + 1} failed: {exc}"
            print(f"  ❌ {err}")
            return {"output_analysis": "\n\n".join(results), "errors": [err]}

    combined = "\n\n".join(results)
    print("  ✅ Output schema analysis complete.")
    return {"output_analysis": combined, "errors": []}
