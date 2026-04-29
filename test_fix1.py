from agents.architectural_planner import plan_architecture
from agents.geometry_engine import generate_geometry
from agents.design_validator import validate_and_fix
from agents.furniture_placer import place_furniture
from cad.dxf_generator import generate_dxf
import time

req = {
    'plot_width': 40, 'plot_height': 50, 'bedrooms': 3, 'bathrooms': 2,
    'house_type': 'bungalow', 'style': 'traditional', 'living_room': True,
    'dining': True, 'kitchen': 'open', 'balcony': True, 'parking': False,
    'pooja_room': True, 'vastu': False, 'main_entrance': 'south', 'special': ''
}

print('Running with small room zone sharing logic...')
plan = plan_architecture(req)
layout = generate_geometry(req, plan)
layout, issues = validate_and_fix(layout, req, plan)
layout = place_furniture(layout)

timestamp = int(time.time() * 1000) % 100000
output_file = f'outputs/test_fix1_v{timestamp}.dxf'
generate_dxf(layout, output_file, req)

print(f'Done! Generated {output_file}')
print()
print('Room Layout:')
for room in layout['rooms']:
    print(f"  {room['name']:20} ({room['x']:6.1f}, {room['y']:6.1f}) {room['width']:6.1f}x{room['height']:6.1f}ft")


