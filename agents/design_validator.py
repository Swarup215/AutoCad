WALL = 0.5


def validate_and_fix(layout: dict, requirements: dict, arch_plan: dict, attempt: int = 1) -> tuple:
    """
    Runs rule-based checks and auto-fixes issues.
    Returns (fixed_layout, list_of_issues_found)
    """
    issues = []

    layout = _check_bounds(layout, issues)
    layout = _check_minimum_sizes(layout, issues)
    layout = _check_overlaps(layout, issues)
    layout = _check_rooms_present(layout, requirements, issues)

    return layout, issues


def _check_bounds(layout, issues):
    plot_w = float(layout["plot"]["width"])
    plot_h = float(layout["plot"]["height"])

    for room in layout["rooms"]:
        x, y, w, h = float(room["x"]), float(room["y"]), float(room["width"]), float(room["height"])
        fixed = False

        if x < WALL:
            room["x"] = WALL
            fixed = True
        if y < WALL:
            room["y"] = WALL
            fixed = True
        if x + w > plot_w - WALL:
            room["width"] = round(plot_w - float(room["x"]) - WALL, 2)
            fixed = True
        if y + h > plot_h - WALL:
            room["height"] = round(plot_h - float(room["y"]) - WALL, 2)
            fixed = True

        if fixed:
            issues.append(f"BOUNDS_FIXED: {room['name']} was outside plot — clamped")

    return layout


def _check_minimum_sizes(layout, issues):
    MIN_SIZES = {
        "bedroom":    (10.0, 10.0),
        "bathroom":   (5.0,  6.0),
        "kitchen":    (8.0,  8.0),
        "living":     (10.0, 12.0),
        "dining":     (7.0,  8.0),
        "balcony":    (4.0,  4.0),
        "parking":    (9.0,  16.0),
        "pooja_room": (3.0,  3.0),
        "study_room": (6.0,  6.0),
    }

    plot_w = float(layout["plot"]["width"])
    plot_h = float(layout["plot"]["height"])

    for room in layout["rooms"]:
        rtype = room.get("type", "").lower()
        min_w, min_h = MIN_SIZES.get(rtype, (4.0, 4.0))

        if float(room["width"]) < min_w:
            new_w = min(min_w, plot_w - float(room["x"]) - WALL)
            issues.append(f"SIZE_FIXED: {room['name']} width {room['width']} -> {new_w}")
            room["width"] = round(new_w, 2)

        if float(room["height"]) < min_h:
            new_h = min(min_h, plot_h - float(room["y"]) - WALL)
            issues.append(f"SIZE_FIXED: {room['name']} height {room['height']} -> {new_h}")
            room["height"] = round(new_h, 2)

    return layout


def _check_overlaps(layout, issues):
    rooms = layout["rooms"]

    for i in range(len(rooms)):
        for j in range(i + 1, len(rooms)):
            r1, r2 = rooms[i], rooms[j]
            if _overlaps(r1, r2):
                issues.append(f"OVERLAP_FIXED: {r1['name']} overlaps {r2['name']}")
                # Push r2 to the right of r1, or below if no horizontal space
                plot_w = float(layout["plot"]["width"])
                new_x = float(r1["x"]) + float(r1["width"]) + WALL
                if new_x + float(r2["width"]) <= plot_w - WALL:
                    rooms[j]["x"] = round(new_x, 2)
                else:
                    # Push below r1
                    rooms[j]["y"] = round(float(r1["y"]) + float(r1["height"]) + WALL, 2)
                    rooms[j]["x"] = round(float(r1["x"]), 2)

    return layout


def _check_rooms_present(layout, requirements, issues):
    """Verify all required rooms from requirements actually exist in layout."""
    room_names = [r["name"].lower() for r in layout["rooms"]]

    expected_bedrooms = int(requirements.get("bedrooms", 2))
    expected_bathrooms = int(requirements.get("bathrooms", 1))

    actual_bedrooms = sum(1 for n in room_names if "bedroom" in n)
    actual_bathrooms = sum(1 for n in room_names if "bathroom" in n or "bath" in n)

    if actual_bedrooms < expected_bedrooms:
        issues.append(f"MISSING: Expected {expected_bedrooms} bedrooms, found {actual_bedrooms}")

    if actual_bathrooms < expected_bathrooms:
        issues.append(f"MISSING: Expected {expected_bathrooms} bathrooms, found {actual_bathrooms}")

    if requirements.get("living_room", True):
        if not any("living" in n for n in room_names):
            issues.append("MISSING: Living room not found in layout")

    if requirements.get("dining", True):
        if not any("dining" in n for n in room_names):
            issues.append("MISSING: Dining area not found in layout")

    if not any("kitchen" in n for n in room_names):
        issues.append("MISSING: Kitchen not found in layout")

    return layout


def _overlaps(r1, r2):
    return (
        float(r1["x"]) < float(r2["x"]) + float(r2["width"]) - 0.1 and
        float(r1["x"]) + float(r1["width"]) > float(r2["x"]) + 0.1 and
        float(r1["y"]) < float(r2["y"]) + float(r2["height"]) - 0.1 and
        float(r1["y"]) + float(r1["height"]) > float(r2["y"]) + 0.1
    )
