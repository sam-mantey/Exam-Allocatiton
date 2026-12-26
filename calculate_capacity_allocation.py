import json
import csv

def generate_allocation_numbers():
    print("Loading data...")
    with open('extracted_timetable.json', 'r') as f:
        timetable = json.load(f)
        
    with open('room_dimensions.json', 'r') as f:
        rooms = json.load(f)

    results = []

    for record in timetable:
        date = record.get('Date', '')
        time = record.get('Time', '')
        course = record.get('Course', '')
        cls = record.get('Class', '')
        
        candidates_str = record.get('Candidates', '0')
        try:
            candidates = int(candidates_str)
        except ValueError:
            candidates = 0
            
        venues = record.get('Venues', [])
        
        remaining_students = candidates
        
        for venue in venues:
            venue_upper = venue.upper().strip()
            
            # Find the room in room_dimensions
            found_key = None
            for rk in rooms.keys():
                if rk.upper().replace(' ', '') == venue_upper.replace(' ', ''):
                    found_key = rk
                    break
                    
            allocated = 0
            if found_key:
                # Use course1_capacity to account for alternating columns
                capacity = rooms[found_key].get('course1_capacity', 0)
                allocated = min(remaining_students, capacity)
                remaining_students -= allocated
            else:
                print(f"Warning: Room '{venue}' not found for course '{course}'")
                
            results.append({
                'Date': date,
                'Time': time,
                'Course': course,
                'Class': cls,
                'Total_Candidates': candidates,
                'Venue': found_key if found_key else venue,
                'Allocated_Students': allocated,
                'Remaining_To_Allocate': remaining_students
            })
            
            if remaining_students == 0:
                break
                
        # If after checking all assigned venues there are still students left, log overflow
        if remaining_students > 0:
            results.append({
                'Date': date,
                'Time': time,
                'Course': course,
                'Class': cls,
                'Total_Candidates': candidates,
                'Venue': 'OVERFLOW (No Room Assigned)',
                'Allocated_Students': remaining_students,
                'Remaining_To_Allocate': 0
            })

    # Group the results for a cleaner CSV output
    output_filename = 'allocation_numbers_summary.csv'
    with open(output_filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['Date', 'Time', 'Course', 'Class', 'Total_Candidates', 'Venue', 'Allocated_Students', 'Remaining_To_Allocate'])
        writer.writeheader()
        writer.writerows(results)
        
    print(f"Done! Results written to {output_filename}")

if __name__ == '__main__':
    generate_allocation_numbers()
