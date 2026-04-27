def _num(v):
    try:
        return float(v)
    except Exception:
        return None

def _rect(obj):
    return (
        float(obj["x"]),
        float(obj["y"]),
        float(obj["x"]) + float(obj["width"]),
        float(obj["y"]) + float(obj["height"]),
    )

def _inside(inner, outer):
    ix1, iy1, ix2, iy2 = inner
    ox1, oy1, ox2, oy2 = outer
    return ix1 >= ox1 and iy1 >= oy1 and ix2 <= ox2 and iy2 <= oy2

def validate_json(data):
    if not isinstance(data, dict):
        return False, "Root must be a JSON object."

    required = ["plot", "rooms", "walls", "doors", "windows", "furniture"]
    for key in required:
        if key not in data:
            return False, f"Missing root key: {key}"

    plot = data.get("plot", {})
    plot_w = _num(plot.get("width"))
    plot_h = _num(plot.get("height"))

    if not plot_w or not plot_h or plot_w <= 0 or plot_h <= 0:
        return False, "Plot width/height must be positive numbers."

    plot_rect = (0, 0, plot_w, plot_h)
    room_map = {}

    for room in data["rooms"]:
        for key in ["name", "x", "y", "width", "height"]:
            if key not in room:
                return False, f"Room missing key {key}: {room}"

        x, y, w, h = map(_num, [room["x"], room["y"], room["width"], room["height"]])
        if None in [x, y, w, h] or w <= 0 or h <= 0:
            return False, f"Room has invalid numeric values: {room.get('name')}"

        r = _rect(room)
        if not _inside(r, plot_rect):
            return False, f"Room outside plot: {room.get('name')}"

        room_map[room["name"]] = room

    # Furniture must stay inside assigned room.
    for item in data.get("furniture", []):
        for key in ["type", "room", "x", "y", "width", "height"]:
            if key not in item:
                return False, f"Furniture missing key {key}: {item}"

        if item["room"] not in room_map:
            return False, f"Furniture assigned to unknown room: {item}"

        if not _inside(_rect(item), _rect(room_map[item["room"]])):
            return False, f"Furniture outside room: {item.get('type')} in {item.get('room')}"

    for wall in data["walls"]:
        for key in ["x1", "y1", "x2", "y2", "thickness"]:
            if key not in wall:
                return False, f"Wall missing key {key}: {wall}"
        vals = [_num(wall[k]) for k in ["x1", "y1", "x2", "y2", "thickness"]]
        if None in vals:
            return False, f"Wall has non-numeric value: {wall}"

    for door in data["doors"]:
        for key in ["x", "y", "width", "orientation", "label"]:
            if key not in door:
                return False, f"Door missing key {key}: {door}"
        if door["orientation"] not in ["north", "south", "east", "west"]:
            return False, f"Invalid door orientation: {door}"

    for win in data["windows"]:
        for key in ["x", "y", "width", "orientation", "label"]:
            if key not in win:
                return False, f"Window missing key {key}: {win}"
        if win["orientation"] not in ["horizontal", "vertical"]:
            return False, f"Invalid window orientation: {win}"

    return True, None
