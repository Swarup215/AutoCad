import re

def extract_numeric(text, default):
    try:
        numbers = re.findall(r'\d+', str(text))
        if numbers:
            return float(numbers[0])
    except:
        pass
    return default

def build_fallback_template(answers):
    # Parse basic dimensions from answers
    plot_width = extract_numeric(answers[0]['answer'] if len(answers) > 0 else '', 40.0)
    plot_height = extract_numeric(answers[1]['answer'] if len(answers) > 1 else '', 60.0)
    
    # Version 1 Default Template Layout
    # - Rectangular plot
    # - Living room at bottom/front
    # - Bedroom 1 top-left
    # - Kitchen top-center
    # - Bedroom 2 top-right
    
    wall_thickness = 0.5
    
    json_data = {
        "plot": {
            "width": plot_width,
            "height": plot_height,
            "units": "feet"
        },
        "rooms": [
            {
                "name": "Living Room",
                "x": wall_thickness,
                "y": wall_thickness,
                "width": plot_width - 2*wall_thickness,
                "height": (plot_height / 3) - wall_thickness
            },
            {
                "name": "Kitchen",
                "x": plot_width / 2 - (plot_width / 4),
                "y": (plot_height / 3) * 2,
                "width": plot_width / 2,
                "height": (plot_height / 3) - wall_thickness
            },
            {
                "name": "Bedroom 1",
                "x": wall_thickness,
                "y": (plot_height / 3) * 2,
                "width": plot_width / 4 - wall_thickness,
                "height": (plot_height / 3) - wall_thickness
            },
            {
                "name": "Bedroom 2",
                "x": plot_width / 4 * 3,
                "y": (plot_height / 3) * 2,
                "width": plot_width / 4 - wall_thickness,
                "height": (plot_height / 3) - wall_thickness
            }
        ],
        "walls": [
            {"x1": 0, "y1": 0, "x2": plot_width, "y2": 0, "thickness": wall_thickness},
            {"x1": plot_width, "y1": 0, "x2": plot_width, "y2": plot_height, "thickness": wall_thickness},
            {"x1": plot_width, "y1": plot_height, "x2": 0, "y2": plot_height, "thickness": wall_thickness},
            {"x1": 0, "y1": plot_height, "x2": 0, "y2": 0, "thickness": wall_thickness}
        ],
        "doors": [
            {"x": plot_width / 2 - 1.5, "y": 0, "width": 3, "orientation": "north", "label": "Main Entrance"}
        ],
        "windows": [
            {"x": plot_width / 4, "y": 0, "width": 4, "orientation": "horizontal", "label": "Living Window"}
        ],
        "furniture": [
            {"type": "sofa", "room": "Living Room", "x": plot_width / 2, "y": plot_height / 6, "width": 6, "height": 3}
        ]
    }
    return json_data
