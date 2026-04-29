import re

def extract_numeric(text, default):
    try:
        nums = re.findall(r"\d+(?:\.\d+)?", str(text))
        return float(nums[0]) if nums else default
    except Exception:
        return default

def build_fallback_template(answers=None):
    """
    Static premium fallback template:
    Duplex-style 4 bedroom concept in a 40x60 plot with:
    - 4 bedrooms
    - 2 bathrooms
    - central lift
    - living, dining, kitchen
    - stairs
    This returns ONE stable CAD JSON. It does not depend on LLM coordinates.
    """
    plot_w = 40.0
    plot_h = 60.0
    t = 0.5

    # Optional: if answers include plot size, use them only if reasonable.
    if answers and len(answers) >= 2:
        w = extract_numeric(answers[0].get("answer", ""), plot_w)
        h = extract_numeric(answers[1].get("answer", ""), plot_h)
        if w >= 30 and h >= 45:
            plot_w, plot_h = w, h

    # Template assumes 40x60. If different size is used, keep relative scaling.
    sx, sy = plot_w / 40.0, plot_h / 60.0
    def S(x, y, w=None, h=None):
        if w is None:
            return round(x * sx, 2), round(y * sy, 2)
        return round(x * sx, 2), round(y * sy, 2), round(w * sx, 2), round(h * sy, 2)

    rooms = []
    def room(name, x, y, w, h):
        X, Y, W, H = S(x, y, w, h)
        rooms.append({"name": name, "x": X, "y": Y, "width": W, "height": H})

    # Ground-floor style duplex plan footprint
    room("Living Room", 0, 0, 40, 14)
    room("Dining Area", 0, 14, 16, 10)
    room("Kitchen", 16, 14, 12, 10)
    room("Staircase", 28, 14, 12, 10)

    room("Bedroom 1", 0, 24, 14, 14)
    room("Bath 1", 14, 24, 6, 8)
    room("Lift", 20, 24, 6, 6)
    room("Bedroom 2", 26, 24, 14, 14)

    room("Bedroom 3", 0, 38, 14, 14)
    room("Bath 2", 14, 38, 6, 8)
    room("Lobby / Passage", 20, 38, 6, 14)
    room("Bedroom 4", 26, 38, 14, 14)
    room("Balcony / Sitout", 0, 52, 40, 8)

    walls = []
    def wall(x1, y1, x2, y2):
        X1, Y1 = S(x1, y1)
        X2, Y2 = S(x2, y2)
        walls.append({"x1": X1, "y1": Y1, "x2": X2, "y2": Y2, "thickness": t})

    # Outer walls
    wall(0,0,40,0); wall(40,0,40,60); wall(40,60,0,60); wall(0,60,0,0)

    # Major horizontal partitions
    wall(0,14,40,14)
    wall(0,24,40,24)
    wall(0,38,40,38)
    wall(0,52,40,52)

    # Major vertical partitions
    wall(16,14,16,24)
    wall(28,14,28,24)

    wall(14,24,14,38)
    wall(20,24,20,32)
    wall(26,24,26,38)

    wall(14,38,14,52)
    wall(20,38,20,46)
    wall(26,38,26,52)

    doors = []
    def door(x,y,w,orientation,label):
        X,Y = S(x,y)
        doors.append({"x": X, "y": Y, "width": round(w*sx if orientation in ["north","south"] else w*sy,2), "orientation": orientation, "label": label})

    door(18,0,4,"north","Main Entrance")
    door(6,14,3,"north","Living to Dining")
    door(20,14,3,"north","Living to Kitchen")
    door(32,14,3,"north","Living to Staircase")
    door(5,24,3,"north","Dining to Bedroom 1")
    door(14,27,2.5,"east","Bedroom 1 to Bath 1")
    door(31,24,3,"north","Stair to Bedroom 2")
    door(5,38,3,"north","Bedroom 1 to Bedroom 3")
    door(14,41,2.5,"east","Bedroom 3 to Bath 2")
    door(31,38,3,"north","Bedroom 2 to Bedroom 4")
    door(22,24,3,"north","Lift Door")
    door(18,52,4,"north","Balcony Door")

    windows = []
    def win(x,y,w,orientation,label):
        X,Y = S(x,y)
        windows.append({"x": X, "y": Y, "width": round(w*sx if orientation=="horizontal" else w*sy,2), "orientation": orientation, "label": label})

    win(4,0,6,"horizontal","Living Window")
    win(30,0,6,"horizontal","Living Window")
    win(0,17,4,"vertical","Dining Window")
    win(20,24,4,"horizontal","Kitchen Window")
    win(0,29,5,"vertical","Bedroom 1 Window")
    win(40,29,5,"vertical","Bedroom 2 Window")
    win(0,43,5,"vertical","Bedroom 3 Window")
    win(40,43,5,"vertical","Bedroom 4 Window")
    win(4,60,6,"horizontal","Balcony Window")
    win(30,60,6,"horizontal","Balcony Window")
    win(14,32,3,"horizontal","Bath 1 Vent")
    win(14,46,3,"horizontal","Bath 2 Vent")

    furniture = []
    def furn(tp, room_name, x, y, w, h):
        X,Y,W,H = S(x,y,w,h)
        furniture.append({"type": tp, "room": room_name, "x": X, "y": Y, "width": W, "height": H})

    furn("sofa","Living Room",4,3,10,3)
    furn("center_table","Living Room",7,7,4,2)
    furn("tv_unit","Living Room",23,1,8,1.2)
    furn("dining_table","Dining Area",4,17,7,3)
    furn("kitchen_counter","Kitchen",17,20.5,10,2)
    furn("stove","Kitchen",17.5,21,2,1.4)
    furn("sink","Kitchen",21,21,2,1.4)

    furn("stair","Staircase",30,16,8,6)
    furn("lift","Lift",21,25,4,4)

    furn("bed","Bedroom 1",2,29,6,7)
    furn("wardrobe","Bedroom 1",10,29,2.5,6)
    furn("bed","Bedroom 2",28,29,6,7)
    furn("wardrobe","Bedroom 2",36,29,2.5,6)
    furn("bed","Bedroom 3",2,43,6,7)
    furn("wardrobe","Bedroom 3",10,43,2.5,6)
    furn("bed","Bedroom 4",28,43,6,7)
    furn("wardrobe","Bedroom 4",36,43,2.5,6)

    furn("toilet","Bath 1",15,24.7,2,2.5)
    furn("washbasin","Bath 1",17.2,24.7,2,1.5)
    furn("shower","Bath 1",15,29,3,2.5)
    furn("toilet","Bath 2",15,38.7,2,2.5)
    furn("washbasin","Bath 2",17.2,38.7,2,1.5)
    furn("shower","Bath 2",15,43,3,2.5)

    return {
        "plot": {"width": plot_w, "height": plot_h, "units": "feet"},
        "rooms": rooms,
        "walls": walls,
        "doors": doors,
        "windows": windows,
        "furniture": furniture
    }
