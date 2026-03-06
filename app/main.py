"""
CLI entry point for the EDI Mapping Agent.

Usage:
    python -m app.main <input_schema> <output_schema> <map_file>

Example:
    python -m app.main data/input.json data/output.json data/mapping.md
"""

import sys
import os
from graph import build_graph


def main():
    if len(sys.argv) != 4:
        print(
            "Usage:  python -m app.main <input_schema> <output_schema> <map_file>\n"
            "\n"
            "Arguments:\n"
            "  input_schema   Path to the input/source schema file\n"
            "  output_schema  Path to the output/target schema file\n"
            "  map_file       Path to the mapping specification file\n"
        )
        sys.exit(1)

    input_path = os.path.abspath(sys.argv[1])
    output_path = os.path.abspath(sys.argv[2])
    map_path = os.path.abspath(sys.argv[3])

    print("=" * 60)
    print("  🚀  EDI Mapping Agent")
    print("=" * 60)
    print(f"  Input Schema : {input_path}")
    print(f"  Output Schema: {output_path}")
    print(f"  Map File     : {map_path}")
    print("=" * 60)

    # Validate that files exist before starting the graph
    for path, label in [
        (input_path, "Input schema"),
        (output_path, "Output schema"),
        (map_path, "Map file"),
    ]:
        if not os.path.isfile(path):
            print(f"❌ {label} not found: {path}")
            sys.exit(1)

    # Build and invoke the LangGraph workflow
    workflow = build_graph()

    initial_state = {
        "input_schema_path": input_path,
        "output_schema_path": output_path,
        "map_file_path": map_path,
        "input_content": "",
        "output_content": "",
        "map_content": "",
        "input_analysis": "",
        "output_analysis": "",
        "map_analysis": [],
        "final_report": "",
        "final_report_path": "",
        "errors": [],
    }

    print("\n▶ Starting the agent graph …\n")
    final_state = workflow.invoke(initial_state)

    # ── Print summary ───────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("  📊  EXECUTION SUMMARY")
    print("=" * 60)

    errors = final_state.get("errors", [])
    if errors:
        print("  ⚠  Errors encountered:")
        for err in errors:
            print(f"     • {err}")
    else:
        print("  ✅ No errors.")

    report_path = final_state.get("final_report_path", "")
    if report_path:
        print(f"\n  📄 Mapping Guide saved to:\n     {report_path}")
    else:
        print("\n  ❌ No report was generated.")

    print("=" * 60)


if __name__ == "__main__":
    main()
