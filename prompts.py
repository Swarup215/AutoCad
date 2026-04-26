import json

def build_gemma_prompt(answers):
    system_prompt = "You are a professional architectural CAD JSON planner. Your job is to convert user requirements into a strict JSON layout for a 2D AutoCAD DXF generator. Output only valid JSON. No markdown. No explanation. All units are feet. Origin is bottom-left. Use realistic room dimensions. Keep rooms inside the plot. Do not overlap rooms. Use only horizontal and vertical walls. Doors must be on walls. Windows must be on exterior walls. Furniture must stay inside rooms."

    schema = {
      "plot": {
        "width": 0,
        "height": 0,
        "units": "feet"
      },
      "rooms": [
        {
          "name": "string",
          "x": 0,
          "y": 0,
          "width": 0,
          "height": 0
        }
      ],
      "walls": [
        {
          "x1": 0,
          "y1": 0,
          "x2": 0,
          "y2": 0,
          "thickness": 0.5
        }
      ],
      "doors": [
        {
          "x": 0,
          "y": 0,
          "width": 0,
          "orientation": "north | south | east | west",
          "label": "string"
        }
      ],
      "windows": [
        {
          "x": 0,
          "y": 0,
          "width": 0,
          "orientation": "horizontal | vertical",
          "label": "string"
        }
      ],
      "furniture": [
        {
          "type": "bed | wardrobe | sofa | center_table | tv_unit | kitchen_counter | stove | sink | toilet | washbasin | shower",
          "room": "string",
          "x": 0,
          "y": 0,
          "width": 0,
          "height": 0
        }
      ]
    }

    user_prompt = "User Requirements:\n"
    for i, answer in enumerate(answers):
        user_prompt += f"{i+1}. {answer['question']}\nAnswer: {answer['answer']}\n\n"

    user_prompt += "JSON Schema:\n" + json.dumps(schema, indent=2) + "\n\n"
    user_prompt += "Ensure coordinates start at (0,0) and the layout is strictly 2D."

    return system_prompt, user_prompt
