import json

with open("extracted_timetable.json") as f:
    timetable = json.load(f)

with open("room_dimensions.json") as f:
    dimensions = json.load(f)

all_venues = set()
for record in timetable:
    for venue in record.get("Venues", []):
        v = venue.upper().replace(" ", "")
        all_venues.add(v)

known_venues = {k.upper().replace(" ", "") for k in dimensions.keys()}

missing = sorted(all_venues - known_venues - {""})
print("Missing dimensions for the following venues:")
for m in missing:
    print(m)
