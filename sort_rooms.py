import json
import re

def natural_sort_key(s):
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]

with open('room_dimensions.json', 'r') as f:
    rooms = json.load(f)

# Sort the dictionary by keys naturally
sorted_rooms = {k: rooms[k] for k in sorted(rooms.keys(), key=natural_sort_key)}

with open('room_dimensions.json', 'w') as f:
    json.dump(sorted_rooms, f, indent=4)
