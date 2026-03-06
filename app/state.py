"""
LangGraph State Schema for the EDI Mapping Agent.

This TypedDict defines the shared state that flows through every node
in the graph. Each agent node reads what it needs and writes back its
analysis results.
"""

from typing import TypedDict, Dict, Any, List, Annotated
import operator


class AgentState(TypedDict):
    # ── File paths (set once at the start) ──────────────────────────
    input_schema_path: str
    output_schema_path: str
    map_file_path: str

    # ── Raw file contents (populated by the load_files node) ────────
    input_content: str
    output_content: str
    map_content: str

    # ── Analysis results from parallel agent nodes ──────────────────
    input_analysis: str          # structured summary from input agent
    output_analysis: str         # structured summary from output agent
    # Map analysis uses Annotated + operator.add so that chunked
    # results can be *appended* to the list across iterations.
    map_analysis: Annotated[list, operator.add]

    # ── Final outputs ──────────────────────────────────────────────
    final_report: str            # the generated markdown report body
    final_report_path: str       # path where the .md was saved
    errors: Annotated[list, operator.add]   # collect errors from any node
