import json

with open('room_dimensions.json', 'r') as f:
    rooms = json.load(f)

for room, dims in rooms.items():
    cols = dims['cols']
    rows = dims['rows']
    
    # Calculate capacities based on alternating columns
    total = cols * rows
    course1_cols = (cols + 1) // 2
    course2_cols = cols // 2
    
    dims['total_capacity'] = total
    dims['course1_capacity'] = course1_cols * rows
    dims['course2_capacity'] = course2_cols * rows

with open('room_dimensions.json', 'w') as f:
    json.dump(rooms, f, indent=4)
