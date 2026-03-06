"""
LangGraph workflow definition.

Graph topology:
                     ┌──► analyze_input  ──┐
  START ──► load ────┼──► analyze_output ──┼──► generate_report ──► END
                     └──► analyze_map    ──┘

- `load_files` reads the three files from disk into the state.
- The three analyse nodes run in **parallel** (fan-out).
- `report_node` waits for all three to finish (fan-in) before
  synthesising the final Mapping Guide document.
"""

from langgraph.graph import StateGraph, START, END
from state import AgentState
from utils.file_reader import read_file
from agents.analyze_input_node import analyze_input_node
from agents.analyze_output_node import analyze_output_node
from agents.analyze_map_node import analyze_map_node
from agents.report_node import report_node


# ── Helper node: load raw file contents into the state ──────────────

def load_files(state: AgentState) -> dict:
    """Read the three user-provided files and inject their text into state."""
    print("\n📂 [Load Files] Reading input files …")
    errors = []

    def _safe_read(path: str, label: str) -> str:
        try:
            text = read_file(path)
            print(f"  ✅ {label}: {len(text)} chars loaded.")
            return text
        except FileNotFoundError as exc:
            msg = f"{label} – {exc}"
            print(f"  ❌ {msg}")
            errors.append(msg)
            return ""

    input_text = _safe_read(state["input_schema_path"], "Input Schema")
    output_text = _safe_read(state["output_schema_path"], "Output Schema")
    map_text = _safe_read(state["map_file_path"], "Map File")

    return {
        "input_content": input_text,
        "output_content": output_text,
        "map_content": map_text,
        "errors": errors,
    }


# ── Build the graph ─────────────────────────────────────────────────

def build_graph():
    """Construct and compile the LangGraph StateGraph."""
    graph = StateGraph(AgentState)

    # Register nodes
    graph.add_node("load_files", load_files)
    graph.add_node("analyze_input", analyze_input_node)
    graph.add_node("analyze_output", analyze_output_node)
    graph.add_node("analyze_map", analyze_map_node)
    graph.add_node("generate_report", report_node)

    # ── Edges ───────────────────────────────────────────────────────
    # START ➜ load_files
    graph.add_edge(START, "load_files")

    # Fan-out: load_files ➜ three parallel analysis agents
    graph.add_edge("load_files", "analyze_input")
    graph.add_edge("load_files", "analyze_output")
    graph.add_edge("load_files", "analyze_map")

    # Fan-in: all three analysis agents ➜ report generation
    graph.add_edge("analyze_input", "generate_report")
    graph.add_edge("analyze_output", "generate_report")
    graph.add_edge("analyze_map", "generate_report")

    # report ➜ END
    graph.add_edge("generate_report", END)

    return graph.compile()
