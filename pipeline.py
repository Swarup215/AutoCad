import json
import os

from agents.architectural_planner import plan_architecture
from agents.geometry_engine import generate_geometry
from agents.design_validator import validate_and_fix
from agents.furniture_placer import place_furniture
from cad.dxf_generator import generate_dxf
from cad.dwg_converter import convert_dxf_to_dwg


def run_pipeline(requirements: dict, status_callback=None) -> dict:
    """
    Orchestrates all agents in sequence.
    status_callback(message) updates the UI with progress.
    Returns result dict with all paths and metadata.
    """

    def status(msg):
        if status_callback:
            status_callback(msg)

    os.makedirs("outputs", exist_ok=True)
    all_issues = []

    # Agent 2: Architectural Planning
    status("🏛️ Agent 2: Planning architectural layout...")
    arch_plan = plan_architecture(requirements)

    # Agent 3: Geometry Generation
    status("📐 Agent 3: Calculating exact room coordinates...")
    layout = generate_geometry(requirements, arch_plan)

    # Agent 4: Validation + Auto-fix (up to 3 attempts)
    status("✅ Agent 4: Validating layout and fixing issues...")
    for attempt in range(1, 4):
        layout, issues = validate_and_fix(layout, requirements, arch_plan, attempt)
        all_issues.extend(issues)
        if not issues:
            break
        status(f"🔧 Agent 4: Fixed {len(issues)} issue(s) — attempt {attempt}/3")

    # Agent 5: Furniture Placement
    status("🛋️ Agent 5: Placing furniture...")
    layout = place_furniture(layout)

    # Save JSON
    json_path = "outputs/plan.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(layout, f, indent=2)

    # Agent 6: DXF Generation
    status("🏗️ Agent 6: Generating DXF file...")
    dxf_path = "outputs/house_plan.dxf"
    generate_dxf(layout, dxf_path, requirements)

    # DWG Conversion
    status("📁 Converting DXF to DWG...")
    dwg_path, dwg_error = convert_dxf_to_dwg(dxf_path, "outputs")

    status("✅ Done!")

    return {
        "layout":    layout,
        "arch_plan": arch_plan,
        "json_path": json_path,
        "dxf_path":  dxf_path,
        "dwg_path":  dwg_path,
        "dwg_error": dwg_error,
        "issues":    all_issues,
    }
