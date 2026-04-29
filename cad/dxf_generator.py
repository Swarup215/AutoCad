import ezdxf
from ezdxf.enums import TextEntityAlignment

WALL_COLOR      = 7
ROOM_COLOR      = 8
DOOR_COLOR      = 1
WINDOW_COLOR    = 4
FURNITURE_COLOR = 5
TEXT_COLOR      = 2
DIM_COLOR       = 1
TITLE_COLOR     = 3


def feet_label(v):
    try:
        v = float(v)
    except Exception:
        return str(v)
    ft = int(v)
    inch = round((v - ft) * 12)
    return f"{ft}'" if inch == 0 else f"{ft}'-{inch}\""


def _rect(x, y, w, h):
    return [(x, y), (x+w, y), (x+w, y+h), (x, y+h), (x, y)]


def _text(msp, text, pos, height=0.45, layer="TEXT", color=TEXT_COLOR,
          align=TextEntityAlignment.MIDDLE_CENTER, rotation=0):
    ent = msp.add_text(str(text), dxfattribs={
        "layer": layer, "height": height,
        "color": color, "rotation": rotation
    })
    ent.set_placement(pos, align=align)


def _poly(msp, pts, layer, color, lw=20):
    msp.add_lwpolyline(pts, close=True, dxfattribs={
        "layer": layer, "color": color, "lineweight": lw
    })


def _line(msp, p1, p2, layer, color, lw=20):
    msp.add_line(p1, p2, dxfattribs={
        "layer": layer, "color": color, "lineweight": lw
    })


def draw_room(msp, room):
    x, y, w, h = float(room["x"]), float(room["y"]), float(room["width"]), float(room["height"])
    _poly(msp, _rect(x, y, w, h), "ROOMS", ROOM_COLOR, 8)
    # Room name
    _text(msp, room["name"], (x + w/2, y + h/2 + 0.3),
          height=min(0.75, max(0.3, min(w, h) * 0.07)))
    # Dimensions
    _text(msp, f"{feet_label(w)} x {feet_label(h)}",
          (x + w/2, y + h/2 - 0.45), height=0.3)


def draw_wall(msp, wall):
    x1, y1 = float(wall["x1"]), float(wall["y1"])
    x2, y2 = float(wall["x2"]), float(wall["y2"])
    t = float(wall.get("thickness", 0.5))

    if abs(y1 - y2) < 1e-6:  # horizontal wall
        x = min(x1, x2)
        _poly(msp, _rect(x, y1 - t/2, abs(x2-x1), t), "WALLS", WALL_COLOR, 50)
    elif abs(x1 - x2) < 1e-6:  # vertical wall
        y = min(y1, y2)
        _poly(msp, _rect(x1 - t/2, y, t, abs(y2-y1)), "WALLS", WALL_COLOR, 50)
    else:
        _line(msp, (x1, y1), (x2, y2), "WALLS", WALL_COLOR, 50)


def draw_door(msp, door):
    x, y = float(door["x"]), float(door["y"])
    w = float(door["width"])
    o = door.get("orientation", "north").lower()
    label = door.get("label", "Door")

    if o == "north":
        _line(msp, (x, y), (x+w, y), "DOORS", DOOR_COLOR, 25)
        msp.add_arc((x, y), w, 0, 90,
                    dxfattribs={"layer": "DOORS", "color": DOOR_COLOR})
        _text(msp, label, (x+w/2, y+0.4), 0.22, "DOORS", DOOR_COLOR)
    elif o == "south":
        _line(msp, (x, y), (x+w, y), "DOORS", DOOR_COLOR, 25)
        msp.add_arc((x+w, y), w, 180, 270,
                    dxfattribs={"layer": "DOORS", "color": DOOR_COLOR})
        _text(msp, label, (x+w/2, y-0.4), 0.22, "DOORS", DOOR_COLOR)
    elif o == "east":
        _line(msp, (x, y), (x, y+w), "DOORS", DOOR_COLOR, 25)
        msp.add_arc((x, y), w, 90, 180,
                    dxfattribs={"layer": "DOORS", "color": DOOR_COLOR})
        _text(msp, label, (x+0.5, y+w/2), 0.22, "DOORS", DOOR_COLOR, rotation=90)
    else:
        _line(msp, (x, y), (x, y+w), "DOORS", DOOR_COLOR, 25)
        msp.add_arc((x, y), w, 0, 90,
                    dxfattribs={"layer": "DOORS", "color": DOOR_COLOR})
        _text(msp, label, (x-0.5, y+w/2), 0.22, "DOORS", DOOR_COLOR, rotation=90)


def draw_window(msp, win):
    x, y = float(win["x"]), float(win["y"])
    w = float(win["width"])
    o = win.get("orientation", "horizontal")

    if o == "vertical":
        _line(msp, (x, y), (x, y+w), "WINDOWS", WINDOW_COLOR, 35)
        _line(msp, (x+0.18, y), (x+0.18, y+w), "WINDOWS", WINDOW_COLOR, 15)
    else:
        _line(msp, (x, y), (x+w, y), "WINDOWS", WINDOW_COLOR, 35)
        _line(msp, (x, y+0.18), (x+w, y+0.18), "WINDOWS", WINDOW_COLOR, 15)


def draw_furniture(msp, f):
    x, y, w, h = float(f["x"]), float(f["y"]), float(f["width"]), float(f["height"])
    ftype = f.get("type", "furniture")
    label = ftype.replace("_", " ").title()

    _poly(msp, _rect(x, y, w, h), "FURNITURE", FURNITURE_COLOR, 15)
    _text(msp, label, (x+w/2, y+h/2),
          height=max(0.18, min(w, h) * 0.12), layer="FURNITURE", color=FURNITURE_COLOR)

    # Type-specific detail lines
    if ftype == "bed":
        _poly(msp, _rect(x+0.25, y+0.25, w-0.5, min(1.0, h*0.25)),
              "FURNITURE", FURNITURE_COLOR, 8)
    elif ftype == "sofa":
        _line(msp, (x, y+h*0.4), (x+w, y+h*0.4), "FURNITURE", FURNITURE_COLOR, 8)
        _line(msp, (x+w/3, y), (x+w/3, y+h*0.4), "FURNITURE", FURNITURE_COLOR, 8)
        _line(msp, (x+2*w/3, y), (x+2*w/3, y+h*0.4), "FURNITURE", FURNITURE_COLOR, 8)
    elif ftype in ["toilet", "washbasin", "sink"]:
        msp.add_circle((x+w/2, y+h/2), min(w, h)/3,
                       dxfattribs={"layer": "FURNITURE", "color": FURNITURE_COLOR})
    elif ftype == "stair":
        steps = 6
        for i in range(1, steps):
            xx = x + w * i / steps
            _line(msp, (xx, y), (xx, y+h), "FURNITURE", FURNITURE_COLOR, 8)


def add_dimensions(msp, plot_w, plot_h):
    off = 3.0
    # Bottom dimension (width)
    _line(msp, (0, -off), (plot_w, -off), "DIMENSIONS", DIM_COLOR)
    _line(msp, (0, 0), (0, -off), "DIMENSIONS", DIM_COLOR)
    _line(msp, (plot_w, 0), (plot_w, -off), "DIMENSIONS", DIM_COLOR)
    _text(msp, f"Width: {feet_label(plot_w)}", (plot_w/2, -off-0.6),
          0.5, "DIMENSIONS", DIM_COLOR)

    # Right dimension (height)
    x = plot_w + off
    _line(msp, (x, 0), (x, plot_h), "DIMENSIONS", DIM_COLOR)
    _line(msp, (plot_w, 0), (x, 0), "DIMENSIONS", DIM_COLOR)
    _line(msp, (plot_w, plot_h), (x, plot_h), "DIMENSIONS", DIM_COLOR)
    _text(msp, f"Height: {feet_label(plot_h)}", (x+0.7, plot_h/2),
          0.5, "DIMENSIONS", DIM_COLOR, rotation=90)


def add_title(msp, requirements):
    bedrooms = requirements.get("bedrooms", "?")
    bathrooms = requirements.get("bathrooms", "?")
    style = requirements.get("style", "").title()
    plot_w = requirements.get("plot_width", "?")
    plot_h = requirements.get("plot_height", "?")

    _text(msp, f"AI GENERATED FLOOR PLAN — {style}",
          (0, -7), 0.75, "TITLE", TITLE_COLOR,
          align=TextEntityAlignment.LEFT)
    _text(msp, f"{plot_w}x{plot_h} ft  |  {bedrooms} Bed  |  {bathrooms} Bath  |  Units: Feet",
          (0, -8.2), 0.42, "TITLE", TITLE_COLOR,
          align=TextEntityAlignment.LEFT)


def generate_dxf(layout: dict, output_path: str, requirements: dict = None):
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.FT

    layers = [
        ("WALLS", WALL_COLOR), ("ROOMS", ROOM_COLOR),
        ("DOORS", DOOR_COLOR), ("WINDOWS", WINDOW_COLOR),
        ("FURNITURE", FURNITURE_COLOR), ("TEXT", TEXT_COLOR),
        ("DIMENSIONS", DIM_COLOR), ("TITLE", TITLE_COLOR),
    ]
    for name, color in layers:
        if name not in doc.layers:
            doc.layers.add(name, color=color)

    msp = doc.modelspace()
    plot = layout["plot"]
    plot_w = float(plot["width"])
    plot_h = float(plot["height"])

    for room in layout.get("rooms", []):
        draw_room(msp, room)

    for wall in layout.get("walls", []):
        draw_wall(msp, wall)

    for win in layout.get("windows", []):
        draw_window(msp, win)

    for door in layout.get("doors", []):
        draw_door(msp, door)

    for f in layout.get("furniture", []):
        draw_furniture(msp, f)

    add_dimensions(msp, plot_w, plot_h)

    if requirements:
        add_title(msp, requirements)

    doc.saveas(output_path)
    return output_path
