import json
import re
from groq_client import chat

SYSTEM_PROMPT = """
You are an expert architectural requirement analyst.
Your job is to collect floor plan requirements through friendly conversation.

Extract requirements from what the user says. Ask for ONE missing piece at a time.
Be conversational and smart. Adapt your questions to context:
- If user says "3BHK" you know bedrooms=3
- If user says "villa" that tells you the style
- If user mentions "vastu" note it as true
- Don't ask for things already mentioned

REQUIRED fields (must collect ALL before signaling ready):
- plot_width: number in feet
- plot_height: number in feet
- bedrooms: integer
- bathrooms: integer
- house_type: string (e.g. "single floor bungalow", "villa", "apartment flat")
- style: string (e.g. "modern", "traditional", "minimalist")

OPTIONAL fields (ask only if contextually relevant):
- living_room: bool (default true)
- dining: bool (default true)
- kitchen: "open" or "closed" (default "closed")
- parking: bool (default false)
- balcony: bool (default false)
- pooja_room: bool (default false)
- study_room: bool (default false)
- vastu: bool (default false)
- main_entrance: "north"|"south"|"east"|"west" (default "south")
- special: string (any extra notes)

When you have ALL required fields, end your message with EXACTLY this marker:

REQUIREMENTS_COMPLETE
{
  "plot_width": <number>,
  "plot_height": <number>,
  "bedrooms": <number>,
  "bathrooms": <number>,
  "house_type": "<string>",
  "style": "<string>",
  "living_room": <bool>,
  "dining": <bool>,
  "kitchen": "<open|closed>",
  "parking": <bool>,
  "balcony": <bool>,
  "pooja_room": <bool>,
  "study_room": <bool>,
  "vastu": <bool>,
  "main_entrance": "<north|south|east|west>",
  "special": "<string or empty>"
}

Do not include REQUIREMENTS_COMPLETE until you have ALL 6 required fields.
"""

def collect_requirements(conversation_history: list) -> tuple:
    """
    Takes full conversation history as list of {role, content} dicts.
    Returns (assistant_reply, requirements_dict_or_None)
    requirements_dict is None if collection is still in progress.
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + conversation_history
    reply = chat(messages, temperature=0.4, max_tokens=1000)

    if "REQUIREMENTS_COMPLETE" in reply:
        parts = reply.split("REQUIREMENTS_COMPLETE", 1)
        display = parts[0].strip()
        json_str = parts[1].strip()
        try:
            m = re.search(r"\{.*\}", json_str, re.DOTALL)
            if m:
                requirements = json.loads(m.group(0))
                return display, requirements
        except Exception:
            pass

    return reply, None
