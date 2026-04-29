import json

SYSTEM_PROMPT = """
You are a professional architectural CAD JSON planner.

Return ONLY valid JSON. No markdown. No explanation.
All units are feet. Origin (0,0) is bottom-left.
Use only horizontal and vertical geometry.
Keep all rooms inside the plot.
Do not overlap rooms.
Doors must be on walls.
Windows must be on exterior walls.
Furniture must stay inside rooms.

You are generating a DUPLEX-STYLE 2D CAD PLAN with:
- 4 bedrooms
- 2 bathrooms
- living room
- dining area
- kitchen
- staircase
- lift
- balcony/sitout

Use realistic residential planning. Output must match the schema exactly.
"""

SCHEMA = {
    "plot": {"width": 40, "height": 60, "units": "feet"},
    "rooms": [{"name": "string", "x": 0, "y": 0, "width": 0, "height": 0}],
    "walls": [{"x1": 0, "y1": 0, "x2": 0, "y2": 0, "thickness": 0.5}],
    "doors": [{"x": 0, "y": 0, "width": 0, "orientation": "north | south | east | west", "label": "string"}],
    "windows": [{"x": 0, "y": 0, "width": 0, "orientation": "horizontal | vertical", "label": "string"}],
    "furniture": [{"type": "bed | wardrobe | sofa | center_table | tv_unit | dining_table | kitchen_counter | stove | sink | toilet | washbasin | shower | stair | lift", "room": "string", "x": 0, "y": 0, "width": 0, "height": 0}]
}

def build_gemma_prompt(answers):
    user_prompt = "User answered these static requirements:\n\n"
    for i, item in enumerate(answers, 1):
        user_prompt += f"{i}. {item['question']}\nAnswer: {item['answer']}\n\n"

    user_prompt += """
Generate a clean 40x60 duplex-style 2D floor plan JSON.

Preferred template:
- Living room at front/bottom.
- Dining, kitchen, staircase in middle.
- Four bedrooms in upper/private zone.
- Two bathrooms placed near bedrooms.
- Lift near central passage.
- Balcony/sitout at top/back.
- Main entrance at bottom.

If you cannot confidently generate perfect coordinates, still output the best strict JSON.
The application has deterministic fallback repair.

JSON schema:
"""
    user_prompt += json.dumps(SCHEMA, indent=2)
    return SYSTEM_PROMPT, user_prompt
