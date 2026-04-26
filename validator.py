def validate_json(data):
    if not isinstance(data, dict):
        return False, "Root is not a JSON object."
    
    required_keys = ['plot', 'rooms', 'walls', 'doors', 'windows', 'furniture']
    for k in required_keys:
        if k not in data:
            return False, f"Missing root key: {k}"

    try:
        plot = data['plot']
        plot_w = float(plot['width'])
        plot_h = float(plot['height'])
        if plot_w <= 0 or plot_h <= 0:
            return False, "Plot dimensions must be positive."

        for room in data.get('rooms', []):
            if room['x'] < 0 or room['y'] < 0 or room['width'] <= 0 or room['height'] <= 0:
                return False, f"Room {room.get('name')} has invalid dimensions/coordinates."
            if room['x'] + room['width'] > plot_w or room['y'] + room['height'] > plot_h:
                return False, f"Room {room.get('name')} is outside the plot."

        return True, None
    except Exception as e:
        return False, f"Validation exception: {str(e)}"
