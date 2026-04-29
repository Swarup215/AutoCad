WALL = 0.5  # wall thickness in feet
MIN_ROOM = 4.0  # absolute minimum room size


def _assign_zones(rooms_spec, requirements):
    """
    Hardcoded zone assignment based on room type and count.
    Overrides whatever Agent 2 suggested for reliable placement.
    """
    bedrooms  = [r for r in rooms_spec if r.get("type") == "bedroom"]
    bathrooms = [r for r in rooms_spec if r.get("type") == "bathroom"]
    living    = [r for r in rooms_spec if r.get("type") == "living"]
    dining    = [r for r in rooms_spec if r.get("type") == "dining"]
    kitchen   = [r for r in rooms_spec if r.get("type") == "kitchen"]
    balcony   = [r for r in rooms_spec if r.get("type") == "balcony"]
    pooja     = [r for r in rooms_spec if r.get("type") in ("pooja_room", "pooja")]
    parking   = [r for r in rooms_spec if r.get("type") == "parking"]
    other     = [r for r in rooms_spec if r.get("type") not in
                 {"bedroom","bathroom","living","dining","kitchen",
                  "balcony","pooja_room","pooja","parking"}]

    # Fixed zone assignments — public front, private back
    zone_assignments = []

    # Front row: public spaces
    front_zones = ["front-left", "front-center", "front-right"]
    front_rooms = dining + living + kitchen
    for i, room in enumerate(front_rooms[:3]):
        room["preferred_position"] = front_zones[i]
        zone_assignments.append(room)

    # Back row: bedrooms
    back_zones = ["back-left", "back-center", "back-right"]
    for i, room in enumerate(bedrooms[:3]):
        room["preferred_position"] = back_zones[i]
        if i == 0:
            room["name"] = "Master Bedroom"
        zone_assignments.append(room)

    # Middle row: bathrooms share with bedroom zones (top portion)
    # bathrooms go middle-left and middle-right
    bath_zones = ["middle-left", "middle-right"]
    for i, room in enumerate(bathrooms[:2]):
        room["preferred_position"] = bath_zones[i]
        zone_assignments.append(room)

    # Balcony + Pooja share middle-center zone
    # Balcony takes left half, Pooja takes right half
    for room in balcony:
        room["preferred_position"] = "middle-center"
        zone_assignments.append(room)

    for room in pooja:
        # If no balcony, pooja gets middle-center alone
        # If balcony exists, pooja goes middle-center too (geometry engine splits them)
        used_positions = [r["preferred_position"] for r in zone_assignments]
        if "middle-center" not in used_positions:
            room["preferred_position"] = "middle-center"
        else:
            # Share middle-center — will be placed via free slot scan after balcony
            room["preferred_position"] = "middle-center-shared"
        zone_assignments.append(room)

    # Parking: front-left if available
    for room in parking:
        room["preferred_position"] = "front-left"
        zone_assignments.append(room)

    # Any leftover
    zone_assignments.extend(other)

    return zone_assignments


def generate_geometry(requirements: dict, arch_plan: dict) -> dict:
    plot_w = float(requirements["plot_width"])
    plot_h = float(requirements["plot_height"])

    rooms_spec = sorted(arch_plan.get("rooms", []), key=lambda r: r.get("priority", 99))
    rooms_spec = _assign_zones(rooms_spec, requirements)

    # Build zone grid: 3 columns x 3 rows
    col_w = plot_w / 3
    row_h = plot_h / 3

    zone_map = {
        "front-left":    (0, 0, col_w, row_h),
        "front-center":  (col_w, 0, col_w, row_h),
        "front-right":   (col_w * 2, 0, col_w, row_h),
        "middle-left":   (0, row_h, col_w, row_h),
        "middle-center": (col_w, row_h, col_w, row_h),
        "middle-right":  (col_w * 2, row_h, col_w, row_h),
        "back-left":     (0, row_h * 2, col_w, row_h),
        "back-center":   (col_w, row_h * 2, col_w, row_h),
        "back-right":    (col_w * 2, row_h * 2, col_w, row_h),
    }

    # Small rooms share zones — they get a fraction of a zone, not the full cell
    SMALL_ROOMS = {"bathroom", "balcony", "pooja_room"}

    # Bathroom-to-bedroom zone mapping
    BATHROOM_ZONES = {
        "back-left":   ("back-left",   0, row_h*2,     col_w,  row_h * 0.4),
        "back-right":  ("back-right",  col_w*2, row_h*2, col_w, row_h * 0.4),
        "middle-left": ("middle-left", 0, row_h,   col_w,  row_h * 0.4),
        "middle-right":("middle-right",col_w*2, row_h, col_w,  row_h * 0.4),
    }

    placed = []       # final room dicts
    occupied = []     # (x1,y1,x2,y2) for overlap detection
    used_zones = set()

    def overlaps(x, y, w, h):
        x2, y2 = x + w, y + h
        for (ox1, oy1, ox2, oy2) in occupied:
            if x < ox2 - 0.1 and x2 > ox1 + 0.1 and y < oy2 - 0.1 and y2 > oy1 + 0.1:
                return True
        return False

    def clamp(x, y, w, h):
        w = min(w, plot_w - WALL * 2)
        h = min(h, plot_h - WALL * 2)
        x = max(WALL, min(x, plot_w - w - WALL))
        y = max(WALL, min(y, plot_h - h - WALL))
        return round(x, 2), round(y, 2), round(w, 2), round(h, 2)

    def find_free_slot(w, h):
        step = 1.0
        y = WALL
        while y + h <= plot_h - WALL:
            x = WALL
            while x + w <= plot_w - WALL:
                if not overlaps(x, y, w, h):
                    return x, y
                x += step
            y += step
        # Stack below last placed room
        if occupied:
            max_y = max(oy2 for _, _, _, oy2 in occupied)
        else:
            max_y = WALL
        return WALL, min(max_y + WALL, plot_h - h - WALL)

    for spec in rooms_spec:
        name = spec["name"]
        min_w = max(float(spec.get("min_width", 8)), MIN_ROOM)
        min_h = max(float(spec.get("min_height", 8)), MIN_ROOM)
        preferred = spec.get("preferred_position", "front-center")
        rtype = spec.get("type", "").lower()



        # Special sizing for bathrooms and small rooms
        if rtype == "bathroom":
            if preferred in zone_map:
                zx, zy, zw, zh = zone_map[preferred]
                target_w = zw - WALL
                target_h = zh * 0.85
            else:
                target_w = 6.0
                target_h = 7.0
        elif rtype == "balcony":
            if preferred in zone_map and preferred == "middle-center":
                zx, zy, zw, zh = zone_map[preferred]
                # Take left half of middle-center (will share with pooja on right)
                target_w = (zw / 2) - WALL
                target_h = zh * 0.85
            elif preferred in zone_map:
                zx, zy, zw, zh = zone_map[preferred]
                target_w = zw - WALL
                target_h = zh * 0.85
            else:
                target_w = 8.0
                target_h = 5.0
        elif rtype in ("pooja_room", "pooja"):
            if preferred in zone_map:
                zx, zy, zw, zh = zone_map[preferred]
                target_w = zw * 0.6
                target_h = zh * 0.55
            else:
                target_w = 5.0
                target_h = 5.0
        elif rtype == "parking":
            target_w = max(10.0, col_w * 0.85)
            target_h = max(18.0, row_h * 0.85)
        else:
            # Regular rooms fill their full zone
            if preferred in zone_map:
                zx, zy, zw, zh = zone_map[preferred]
                target_w = max(min_w, zw - WALL)
                target_h = max(min_h, zh - WALL)
            else:
                target_w = max(min_w, plot_w * 0.28)
                target_h = max(min_h, plot_h * 0.25)

        placed_room = False

        # Try preferred zone
        if preferred in zone_map and preferred not in used_zones:
            zx, zy, zw, zh = zone_map[preferred]
            w = min(target_w, zw - WALL)
            h = min(target_h, zh - WALL)
            x, y, w, h = clamp(zx + WALL, zy + WALL, w, h)
            if not overlaps(x, y, w, h):
                placed.append(_make_room(name, rtype, x, y, w, h))
                occupied.append((x, y, x + w, y + h))
                used_zones.add(preferred)
                placed_room = True

        # Try adjacent zones (same row, neighbor columns)
        if not placed_room:
            neighbors = _get_neighbor_zones(preferred)
            for zone in neighbors:
                if zone in zone_map and zone not in used_zones:
                    zx, zy, zw, zh = zone_map[zone]
                    w = min(target_w, zw - WALL)
                    h = min(target_h, zh - WALL)
                    x, y, w, h = clamp(zx + WALL, zy + WALL, w, h)
                    if not overlaps(x, y, w, h):
                        placed.append(_make_room(name, rtype, x, y, w, h))
                        occupied.append((x, y, x + w, y + h))
                        used_zones.add(zone)
                        placed_room = True
                        break

        # Special case: pooja shares middle-center with balcony
        if not placed_room and preferred == "middle-center-shared" and "middle-center" in zone_map:
            zx, zy, zw, zh = zone_map["middle-center"]
            # Place in right half of middle-center zone
            half_w = zw / 2 - WALL
            x, y, w, h = clamp(zx + zw/2, zy + WALL, half_w, target_h)
            if not overlaps(x, y, w, h):
                placed.append(_make_room(name, rtype, x, y, w, h))
                occupied.append((x, y, x+w, y+h))
                placed_room = True

        # Free slot scan fallback
        if not placed_room:
            x, y = find_free_slot(target_w, target_h)
            x, y, w, h = clamp(x, y, target_w, target_h)
            placed.append(_make_room(name, rtype, x, y, w, h))
            occupied.append((x, y, x + w, y + h))

    walls = _generate_walls(placed, plot_w, plot_h)
    doors = _generate_doors(placed, requirements)
    windows = _generate_windows(placed, plot_w, plot_h)

    return {
        "plot": {"width": plot_w, "height": plot_h, "units": "feet"},
        "rooms": placed,
        "walls": walls,
        "doors": doors,
        "windows": windows,
        "furniture": []
    }


def _make_room(name, rtype, x, y, w, h):
    return {
        "name": name,
        "type": rtype,
        "x": round(x, 2),
        "y": round(y, 2),
        "width": round(w, 2),
        "height": round(h, 2)
    }


def _get_neighbor_zones(preferred):
    neighbors = {
        "front-left":    ["front-center", "middle-left"],
        "front-center":  ["front-left", "front-right"],
        "front-right":   ["front-center", "middle-right"],
        "middle-left":   ["middle-center", "front-left", "back-left"],
        "middle-center": ["middle-left", "middle-right"],
        "middle-right":  ["middle-center", "front-right", "back-right"],
        "back-left":     ["back-center", "middle-left"],
        "back-center":   ["back-left", "back-right"],
        "back-right":    ["back-center", "middle-right"],
    }
    return neighbors.get(preferred, [])


def _generate_walls(rooms, plot_w, plot_h):
    walls = [
        {"x1": 0, "y1": 0, "x2": plot_w, "y2": 0, "thickness": WALL},
        {"x1": plot_w, "y1": 0, "x2": plot_w, "y2": plot_h, "thickness": WALL},
        {"x1": plot_w, "y1": plot_h, "x2": 0, "y2": plot_h, "thickness": WALL},
        {"x1": 0, "y1": plot_h, "x2": 0, "y2": 0, "thickness": WALL},
    ]
    for r in rooms:
        x, y, w, h = r["x"], r["y"], r["width"], r["height"]
        walls += [
            {"x1": x, "y1": y, "x2": x + w, "y2": y, "thickness": WALL},
            {"x1": x + w, "y1": y, "x2": x + w, "y2": y + h, "thickness": WALL},
            {"x1": x + w, "y1": y + h, "x2": x, "y2": y + h, "thickness": WALL},
            {"x1": x, "y1": y + h, "x2": x, "y2": y, "thickness": WALL},
        ]
    return walls


def _generate_doors(rooms, requirements):
    doors = []
    entrance = requirements.get("main_entrance", "south").lower()

    for i, room in enumerate(rooms):
        x, y, w, h = room["x"], room["y"], room["width"], room["height"]
        dw = 3.0 if i == 0 else 2.5
        label = "Main Entrance" if i == 0 else f"{room['name']} Door"

        # Main entrance on correct wall
        if i == 0:
            if entrance == "south":
                doors.append({"x": round(x + w/2 - dw/2, 2), "y": round(y, 2),
                              "width": dw, "orientation": "north", "label": label})
            elif entrance == "north":
                doors.append({"x": round(x + w/2 - dw/2, 2), "y": round(y + h, 2),
                              "width": dw, "orientation": "south", "label": label})
            elif entrance == "east":
                doors.append({"x": round(x + w, 2), "y": round(y + h/2 - dw/2, 2),
                              "width": dw, "orientation": "west", "label": label})
            elif entrance == "west":
                doors.append({"x": round(x, 2), "y": round(y + h/2 - dw/2, 2),
                              "width": dw, "orientation": "east", "label": label})
        else:
            doors.append({"x": round(x + w/2 - dw/2, 2), "y": round(y, 2),
                         "width": dw, "orientation": "north", "label": label})

    return doors


def _generate_windows(rooms, plot_w, plot_h):
    windows = []
    margin = WALL + 0.1

    for room in rooms:
        x, y, w, h = room["x"], room["y"], room["width"], room["height"]
        win_w = round(min(4.0, w * 0.45), 2)

        if y <= margin:
            windows.append({"x": round(x + w / 2 - win_w / 2, 2), "y": round(y, 2),
                            "width": win_w, "orientation": "horizontal",
                            "label": f"{room['name']} Window S"})
        if y + h >= plot_h - margin:
            windows.append({"x": round(x + w / 2 - win_w / 2, 2), "y": round(y + h, 2),
                            "width": win_w, "orientation": "horizontal",
                            "label": f"{room['name']} Window N"})
        if x <= margin:
            windows.append({"x": round(x, 2), "y": round(y + h / 2 - win_w / 2, 2),
                            "width": win_w, "orientation": "vertical",
                            "label": f"{room['name']} Window W"})
        if x + w >= plot_w - margin:
            windows.append({"x": round(x + w, 2), "y": round(y + h / 2 - win_w / 2, 2),
                            "width": win_w, "orientation": "vertical",
                            "label": f"{room['name']} Window E"})
    return windows
