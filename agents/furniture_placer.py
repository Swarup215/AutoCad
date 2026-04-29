WALL_PAD = 0.4   # padding from room walls
ITEM_GAP = 0.3   # gap between furniture pieces

FURNITURE_RULES = {
    "living": [
        {"type": "sofa",         "w": 6.0, "h": 2.5},
        {"type": "center_table", "w": 3.0, "h": 1.5},
        {"type": "tv_unit",      "w": 5.0, "h": 1.0},
    ],
    "bedroom": [
        {"type": "bed",      "w": 5.0, "h": 6.5},
        {"type": "wardrobe", "w": 4.0, "h": 2.0},
    ],
    "kitchen": [
        {"type": "kitchen_counter", "w": None, "h": 1.5},  # None = stretch full width
        {"type": "stove",           "w": 2.0,  "h": 1.2},
        {"type": "sink",            "w": 1.5,  "h": 1.2},
    ],
    "dining": [
        {"type": "dining_table", "w": 4.0, "h": 3.0},
    ],
    "bathroom": [
        {"type": "toilet",    "w": 1.5, "h": 2.0},
        {"type": "washbasin", "w": 1.5, "h": 1.5},
        {"type": "shower",    "w": 2.5, "h": 2.5},
    ],
    "study_room": [
        {"type": "study_table", "w": 4.0, "h": 2.0},
        {"type": "chair",       "w": 1.5, "h": 1.5},
    ],
    "pooja_room": [
        {"type": "pooja_unit", "w": 2.0, "h": 1.0},
    ],
}


def place_furniture(layout: dict) -> dict:
    """
    Places furniture inside each room based on room type.
    Guarantees all furniture stays inside room boundaries.
    Returns layout with furniture list populated.
    """
    furniture = []

    for room in layout.get("rooms", []):
        rx = float(room["x"])
        ry = float(room["y"])
        rw = float(room["width"])
        rh = float(room["height"])
        rtype = room.get("type", "").lower()
        rname = room["name"]

        rules = FURNITURE_RULES.get(rtype, [])
        if not rules:
            continue

        # Available inner area
        inner_x = rx + WALL_PAD
        inner_y = ry + WALL_PAD
        inner_w = rw - WALL_PAD * 2
        inner_h = rh - WALL_PAD * 2

        if inner_w < 2.0 or inner_h < 2.0:
            continue  # room too small for any furniture

        placed_in_room = _place_items(rules, rname, inner_x, inner_y, inner_w, inner_h)
        furniture.extend(placed_in_room)

    layout["furniture"] = furniture
    return layout


def _place_items(rules, room_name, ix, iy, iw, ih):
    """
    Places items row by row inside the inner room area.
    Skips items that don't fit.
    """
    items = []
    cursor_x = ix
    cursor_y = iy
    row_h = 0.0

    for rule in rules:
        fw = iw if rule["w"] is None else float(rule["w"])
        fh = float(rule["h"])

        # If item wider than available inner width, skip
        if fw > iw:
            fw = iw

        # Move to next row if no horizontal space
        if cursor_x + fw > ix + iw + 0.01:
            cursor_y += row_h + ITEM_GAP
            cursor_x = ix
            row_h = 0.0

        # Stop if no vertical space
        if cursor_y + fh > iy + ih + 0.01:
            break

        items.append({
            "type": rule["type"],
            "room": room_name,
            "x": round(cursor_x, 2),
            "y": round(cursor_y, 2),
            "width": round(fw, 2),
            "height": round(fh, 2)
        })

        cursor_x += fw + ITEM_GAP
        row_h = max(row_h, fh)

    return items
