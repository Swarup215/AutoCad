import json
import re
from groq_client import chat

SYSTEM_PROMPT = """
You are a professional architect with 20 years of residential design experience.

Given floor plan requirements, create a structured room plan following these principles:

ARCHITECTURAL RULES:
- Public zones (living, dining) near main entrance
- Private zones (bedrooms) away from entrance
- Kitchen always adjacent to dining
- Bathrooms adjacent to bedrooms they serve, never facing main entrance
- Vastu (if true): kitchen=southeast, master bedroom=southwest, pooja=northeast, entrance=south/east
- Balcony attached to living room or master bedroom
- Parking at front near entrance
- Each bathroom must be assigned to serve a specific bedroom

MINIMUM ROOM SIZES (in feet):
- bedroom: 10x10
- bathroom: 5x6
- kitchen: 8x10
- living: 12x14
- dining: 8x10
- balcony: 6x8
- parking: 10x18
- pooja_room: 4x4
- study_room: 8x10

POSITION OPTIONS:
front-left, front-center, front-right
middle-left, middle-center, middle-right
back-left, back-center, back-right

Output ONLY valid JSON, no explanation, no markdown:
{
  "rooms": [
    {
      "name": "Living Room",
      "type": "living",
      "zone": "public",
      "priority": 1,
      "min_width": 12,
      "min_height": 14,
      "preferred_position": "front-center",
      "adjacent_to": ["Dining Area"],
      "notes": "Main gathering space"
    }
  ],
  "entrance_side": "south",
  "layout_strategy": "brief description of overall approach"
}

Priority 1 = place first. Include ALL rooms based on requirements.
For N bedrooms, create N bedroom entries named "Bedroom 1", "Bedroom 2" etc.
For N bathrooms, create N bathroom entries named "Bathroom 1", "Bathroom 2" etc.
"""

def plan_architecture(requirements: dict) -> dict:
    """
    Takes requirements dict from Agent 1.
    Returns architectural plan with room list and layout strategy.
    """
    user_msg = f"""Create a detailed architectural room plan for these requirements:
{json.dumps(requirements, indent=2)}

STRICT PLACEMENT RULES — follow exactly:
- Living room: front-center (near main entrance)
- Kitchen: front-right or front-left
- Dining: front-left or front-right (adjacent to kitchen)
- Bedroom 1 (Master): back-center or back-left
- Bedroom 2: back-left or back-right
- Bedroom 3: back-right (if exists)
- Bathroom 1: must be middle-left or back-left, ALWAYS next to a bedroom
- Bathroom 2: must be middle-right or back-right, ALWAYS next to a bedroom
- Balcony: back-center, attached to living or master bedroom
- Pooja room: front-left corner (vastu: northeast = back-left)
- Parking: front-left or front-right

Every room must get a UNIQUE preferred_position — no two rooms share the same zone.
Total rooms to include:
- {requirements.get('bedrooms', 2)} bedroom(s)
- {requirements.get('bathrooms', 1)} bathroom(s)
- Living room: {requirements.get('living_room', True)}
- Dining: {requirements.get('dining', True)}
- Kitchen: always included
- Balcony: {requirements.get('balcony', False)}
- Pooja room: {requirements.get('pooja_room', False)}
- Parking: {requirements.get('parking', False)}
"""

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_msg}
    ]

    reply = chat(messages, temperature=0.2, max_tokens=3000)

    # Clean and parse JSON
    reply = reply.strip()
    reply = re.sub(r"```json|```", "", reply).strip()

    try:
        return json.loads(reply)
    except Exception:
        m = re.search(r"\{.*\}", reply, re.DOTALL)
        if m:
            return json.loads(m.group(0))
        raise ValueError(f"Architectural planner returned invalid JSON:\n{reply[:300]}")
