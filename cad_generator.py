import ezdxf

def generate_dxf(json_data, output_path):
    doc = ezdxf.new('R2010')
    msp = doc.modelspace()
    
    doc.layers.add("WALLS", color=7)
    doc.layers.add("ROOMS", color=2)
    doc.layers.add("DOORS", color=1)
    doc.layers.add("WINDOWS", color=4)
    doc.layers.add("FURNITURE", color=5)
    doc.layers.add("TEXT", color=7)
    doc.layers.add("DIMENSIONS", color=1)
    doc.layers.add("TITLE", color=3)
    
    plot_w = json_data.get('plot', {}).get('width', 100)
    plot_h = json_data.get('plot', {}).get('height', 100)
    
    # Outer dimensions
    msp.add_text(f"{plot_w}'", dxfattribs={'layer': 'DIMENSIONS', 'height': max(plot_w, plot_h)*0.02, 'color': 1}).set_placement((plot_w/2, plot_h + 2), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    msp.add_text(f"{plot_h}'", dxfattribs={'layer': 'DIMENSIONS', 'height': max(plot_w, plot_h)*0.02, 'color': 1, 'rotation': 90}).set_placement((-2, plot_h/2), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)

    for wall in json_data.get('walls', []):
        x1, y1 = wall['x1'], wall['y1']
        x2, y2 = wall['x2'], wall['y2']
        t = wall.get('thickness', 0.5)
        # Simplify to thick lines
        msp.add_line((x1, y1), (x2, y2), dxfattribs={'layer': 'WALLS', 'lineweight': int(t*100)})
    
    for room in json_data.get('rooms', []):
        x, y = room['x'], room['y']
        w, h = room['width'], room['height']
        points = [(x,y), (x+w, y), (x+w, y+h), (x, y+h), (x, y)]
        msp.add_lwpolyline(points, dxfattribs={'layer': 'ROOMS'})
        
        center_x = x + w/2
        center_y = y + h/2
        text = f"{room.get('name', 'Room')}\n{w}' x {h}'"
        msp.add_text(text, dxfattribs={'layer': 'TEXT', 'height': min(w, h)*0.1}).set_placement((center_x, center_y), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
        
    for door in json_data.get('doors', []):
        x, y = door['x'], door['y']
        w = door['width']
        if door.get('orientation') in ['north', 'south']:
            points = [(x,y), (x+w, y), (x+w, y+w), (x, y)]
        else:
            points = [(x,y), (x, y+w), (x+w, y+w), (x, y)]
        msp.add_lwpolyline(points, dxfattribs={'layer': 'DOORS'})
        
    for window in json_data.get('windows', []):
        x, y = window['x'], window['y']
        w = window['width']
        if window.get('orientation') == 'vertical':
            points = [(x,y), (x, y+w), (x+0.5, y+w), (x+0.5, y)]
        else:
            points = [(x,y), (x+w, y), (x+w, y+0.5), (x, y+0.5)]
        msp.add_lwpolyline(points, dxfattribs={'layer': 'WINDOWS'})

    for furn in json_data.get('furniture', []):
        x, y = furn['x'], furn['y']
        w, h = furn['width'], furn['height']
        points = [(x,y), (x+w, y), (x+w, y+h), (x, y+h), (x, y)]
        msp.add_lwpolyline(points, dxfattribs={'layer': 'FURNITURE'})
        msp.add_text(furn.get('type', 'Furniture'), dxfattribs={'layer': 'TEXT', 'height': min(w,h)*0.2}).set_placement((x+w/2, y+h/2), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
        
    msp.add_text("AI Interior CAD Generator", dxfattribs={'layer': 'TITLE', 'height': max(plot_w, plot_h)*0.05}).set_placement((plot_w/2, -plot_h*0.1), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)

    doc.saveas(output_path)
    return output_path
