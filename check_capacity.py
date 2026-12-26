import json

def check_allocation(course_name, num_students, venues):
    with open('room_dimensions.json', 'r') as f:
        rooms = json.load(f)

    allocation = {}
    remaining_students = num_students

    for venue in venues:
        venue_upper = venue.upper().strip()
        if venue_upper in rooms:
            # course1_capacity accounts for alternating columns
            capacity = rooms[venue_upper]['course1_capacity']
            allocated_to_room = min(remaining_students, capacity)
            allocation[venue_upper] = allocated_to_room
            remaining_students -= allocated_to_room
        else:
            print(f"Warning: Venue {venue} not found in room dimensions.")
            allocation[venue_upper] = 0

    return allocation, remaining_students

if __name__ == "__main__":
    venues = ["GF17", "GF18", "GF19"]
    num_students = 101 # Or 107
    allocation, overflow = check_allocation("FTECH 481 Food Processing Technology I", num_students, venues)
    
    print(f"Allocating {num_students} students to venues: {venues}")
    for venue, count in allocation.items():
        print(f"  {venue}: {count} students")
    
    print(f"Students left (overflow): {overflow}")
