import math
import ezdxf
from ezdxf.enums import TextEntityAlignment

WALL_COLOR = 7
ROOM_COLOR = 8
DOOR_COLOR = 1
WINDOW_COLOR = 4
FURNITURE_COLOR = 5
TEXT_COLOR = 2
DIM_COLOR = 1
TITLE_COLOR = 3

def feet_label(v):
    try:
        v = float(v)
    except Exception:
        return str(v)
    ft = int(v)
    inch = round((v - ft) * 12)
    if inch == 0:
        return f"{ft}'"
    return f"{ft}'-{inch}\""

def rect_points(x, y, w, h):
    return [(x, y), (x+w, y), (x+w, y+h), (x, y+h), (x, y)]

def add_text(msp, text, pos, height=0.45, layer="TEXT", color=TEXT_COLOR, align=TextEntityAlignment.MIDDLE_CENTER, rotation=0):
    ent = msp.add_text(str(text), dxfattribs={
        "layer": layer,
        "height": height,
        "color": color,
        "rotation": rotation
    })
    ent.set_placement(pos, align=align)
    return ent

def add_poly(msp, pts, layer, color, lw=20, close=True):
    return msp.add_lwpolyline(pts, close=close, dxfattribs={
        "layer": layer,
        "color": color,
        "lineweight": lw
    })

def draw_wall(msp, wall):
    x1, y1, x2, y2 = map(float, [wall["x1"], wall["y1"], wall["x2"], wall["y2"]])
    t = float(wall.get("thickness", 0.5))

    # draw as wall rectangle where possible
    if abs(y1-y2) < 1e-6:
        x = min(x1,x2)
        y = y1 - t/2
        add_poly(msp, rect_points(x,y,abs(x2-x1),t), "WALLS", WALL_COLOR, 50)
    elif abs(x1-x2) < 1e-6:
        x = x1 - t/2
        y = min(y1,y2)
        add_poly(msp, rect_points(x,y,t,abs(y2-y1)), "WALLS", WALL_COLOR, 50)
    else:
        msp.add_line((x1,y1),(x2,y2), dxfattribs={"layer":"WALLS","color":WALL_COLOR,"lineweight":50})

def draw_door(msp, door):
    x, y, w = float(door["x"]), float(door["y"]), float(door["width"])
    o = door.get("orientation", "north").lower()
    label = door.get("label", "Door")

    # opening line + arc
    if o == "north":
        msp.add_line((x,y),(x+w,y), dxfattribs={"layer":"DOORS","color":DOOR_COLOR,"lineweight":25})
        msp.add_arc((x,y), w, 0, 90, dxfattribs={"layer":"DOORS","color":DOOR_COLOR})
        add_text(msp, label, (x+w/2, y+0.35), 0.22, "DOORS", DOOR_COLOR)
    elif o == "south":
        msp.add_line((x,y),(x+w,y), dxfattribs={"layer":"DOORS","color":DOOR_COLOR,"lineweight":25})
        msp.add_arc((x+w,y), w, 180, 270, dxfattribs={"layer":"DOORS","color":DOOR_COLOR})
        add_text(msp, label, (x+w/2, y-0.35), 0.22, "DOORS", DOOR_COLOR)
    elif o == "east":
        msp.add_line((x,y),(x,y+w), dxfattribs={"layer":"DOORS","color":DOOR_COLOR,"lineweight":25})
        msp.add_arc((x,y), w, 90, 180, dxfattribs={"layer":"DOORS","color":DOOR_COLOR})
        add_text(msp, label, (x+0.45, y+w/2), 0.22, "DOORS", DOOR_COLOR, rotation=90)
    else:
        msp.add_line((x,y),(x,y+w), dxfattribs={"layer":"DOORS","color":DOOR_COLOR,"lineweight":25})
        msp.add_arc((x,y), w, 0, 90, dxfattribs={"layer":"DOORS","color":DOOR_COLOR})
        add_text(msp, label, (x-0.45, y+w/2), 0.22, "DOORS", DOOR_COLOR, rotation=90)

def draw_window(msp, win):
    x, y, w = float(win["x"]), float(win["y"]), float(win["width"])
    o = win.get("orientation", "horizontal")
    if o == "vertical":
        msp.add_line((x,y),(x,y+w), dxfattribs={"layer":"WINDOWS","color":WINDOW_COLOR,"lineweight":35})
        msp.add_line((x+0.18,y),(x+0.18,y+w), dxfattribs={"layer":"WINDOWS","color":WINDOW_COLOR,"lineweight":15})
    else:
        msp.add_line((x,y),(x+w,y), dxfattribs={"layer":"WINDOWS","color":WINDOW_COLOR,"lineweight":35})
        msp.add_line((x,y+0.18),(x+w,y+0.18), dxfattribs={"layer":"WINDOWS","color":WINDOW_COLOR,"lineweight":15})

def draw_furniture(msp, f):
    x,y,w,h = map(float,[f["x"],f["y"],f["width"],f["height"]])
    typ = f.get("type","furniture").replace("_"," ").title()
    add_poly(msp, rect_points(x,y,w,h), "FURNITURE", FURNITURE_COLOR, 20)
    add_text(msp, typ, (x+w/2,y+h/2), max(0.18, min(w,h)*0.13), "FURNITURE", FURNITURE_COLOR)

    low = f.get("type","").lower()
    if low == "bed":
        add_poly(msp, rect_points(x+0.25,y+0.25,w-0.5,1.0), "FURNITURE", FURNITURE_COLOR, 10)
        msp.add_line((x,y+h*0.28),(x+w,y+h*0.28), dxfattribs={"layer":"FURNITURE","color":FURNITURE_COLOR})
    elif low == "sofa":
        msp.add_line((x,y+h*0.35),(x+w,y+h*0.35), dxfattribs={"layer":"FURNITURE","color":FURNITURE_COLOR})
        msp.add_line((x+w/3,y),(x+w/3,y+h), dxfattribs={"layer":"FURNITURE","color":FURNITURE_COLOR})
        msp.add_line((x+2*w/3,y),(x+2*w/3,y+h), dxfattribs={"layer":"FURNITURE","color":FURNITURE_COLOR})
    elif low in ["toilet","washbasin","sink"]:
        msp.add_circle((x+w/2,y+h/2), min(w,h)/3, dxfattribs={"layer":"FURNITURE","color":FURNITURE_COLOR})
    elif low == "stair":
        step_count = 6
        for i in range(1, step_count):
            xx = x + w*i/step_count
            msp.add_line((xx,y),(xx,y+h), dxfattribs={"layer":"FURNITURE","color":FURNITURE_COLOR})

def add_outer_dimensions(msp, plot_w, plot_h):
    off = 3
    # bottom width
    msp.add_line((0,-off),(plot_w,-off), dxfattribs={"layer":"DIMENSIONS","color":DIM_COLOR})
    msp.add_line((0,0),(0,-off), dxfattribs={"layer":"DIMENSIONS","color":DIM_COLOR})
    msp.add_line((plot_w,0),(plot_w,-off), dxfattribs={"layer":"DIMENSIONS","color":DIM_COLOR})
    add_text(msp, f"Overall Width: {feet_label(plot_w)}", (plot_w/2,-off-0.5), 0.45, "DIMENSIONS", DIM_COLOR)

    # right height
    x = plot_w + off
    msp.add_line((x,0),(x,plot_h), dxfattribs={"layer":"DIMENSIONS","color":DIM_COLOR})
    msp.add_line((plot_w,0),(x,0), dxfattribs={"layer":"DIMENSIONS","color":DIM_COLOR})
    msp.add_line((plot_w,plot_h),(x,plot_h), dxfattribs={"layer":"DIMENSIONS","color":DIM_COLOR})
    add_text(msp, f"Overall Height: {feet_label(plot_h)}", (x+0.6,plot_h/2), 0.45, "DIMENSIONS", DIM_COLOR, rotation=90)

def generate_dxf(json_data, output_path):
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.FT

    layers = [
        ("WALLS", WALL_COLOR), ("ROOMS", ROOM_COLOR), ("DOORS", DOOR_COLOR),
        ("WINDOWS", WINDOW_COLOR), ("FURNITURE", FURNITURE_COLOR),
        ("TEXT", TEXT_COLOR), ("DIMENSIONS", DIM_COLOR), ("TITLE", TITLE_COLOR)
    ]
    for name, color in layers:
        if name not in doc.layers:
            doc.layers.add(name, color=color)

    msp = doc.modelspace()
    plot = json_data["plot"]
    plot_w, plot_h = float(plot["width"]), float(plot["height"])

    # rooms first, faint boundaries
    for room in json_data.get("rooms", []):
        x,y,w,h = map(float,[room["x"],room["y"],room["width"],room["height"]])
        add_poly(msp, rect_points(x,y,w,h), "ROOMS", ROOM_COLOR, 8)
        add_text(msp, room["name"], (x+w/2,y+h/2+0.3), min(0.75, max(0.35, min(w,h)*0.07)), "TEXT", TEXT_COLOR)
        add_text(msp, f"{feet_label(w)} x {feet_label(h)}", (x+w/2,y+h/2-0.45), 0.32, "TEXT", TEXT_COLOR)

    # walls on top
    for wall in json_data.get("walls", []):
        draw_wall(msp, wall)

    for win in json_data.get("windows", []):
        draw_window(msp, win)

    for door in json_data.get("doors", []):
        draw_door(msp, door)

    for f in json_data.get("furniture", []):
        draw_furniture(msp, f)

    add_outer_dimensions(msp, plot_w, plot_h)

    add_text(msp, "AI GENERATED 2D DUPLEX HOUSE PLAN", (0, -7), 0.75, "TITLE", TITLE_COLOR, align=TextEntityAlignment.LEFT)
    add_text(msp, "Static Demo: 4 Bedrooms | 2 Bathrooms | Lift | Staircase | Kitchen | Living", (0, -8.1), 0.42, "TITLE", TITLE_COLOR, align=TextEntityAlignment.LEFT)
    add_text(msp, "Units: Feet | Format: DXF AutoCAD Compatible", (0, -8.8), 0.36, "TITLE", TITLE_COLOR, align=TextEntityAlignment.LEFT)

    doc.saveas(output_path)
    return output_path
