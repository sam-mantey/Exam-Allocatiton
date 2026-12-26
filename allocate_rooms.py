import json # Import json module to read JSON files
import csv  # Import csv module to write the final CSV output

def load_data():
    # Open and load the parsed exam timetable data
    with open('extracted_timetable.json', 'r') as f:
        timetable = json.load(f)
    # Open and load the physical dimensions/capacities of each exam venue
    with open('room_dimensions.json', 'r') as f:
        rooms = json.load(f)
    # Open and load the generated dummy list of all students
    with open('dummy_students.json', 'r') as f:
        students = json.load(f)
    # Return all three datasets to be used by the allocation function
    return timetable, rooms, students

def allocate_rooms():
    # Load all necessary data into variables
    timetable, rooms, students = load_data()
    
    # Create a dictionary to group all students by their specific Class (e.g., 'B1', 'OD6')
    students_by_class = {}
    for s in students:
        # Extract the class name for the current student
        cls = s['Class']
        # If this is the first time we've seen this class, initialize an empty list for it
        if cls not in students_by_class:
            students_by_class[cls] = []
        # Add the student to their respective class list
        students_by_class[cls].append(s)
        
    # Group the timetable data by Exam Session (Date + Time) -> Venue -> Courses assigned to that venue
    sessions = {}
    for record in timetable:
        # Get the date of the exam
        date = record.get('Date')
        # Get the time of the exam
        time = record.get('Time')
        # If either date or time is missing, we can't schedule it, so skip this record
        if not date or not time:
            continue
            
        # Create a unique string identifier for the session (Date + Time)
        session_key = f"{date} | {time}"
        # If this is a new session, initialize empty dictionaries for its courses and venues
        if session_key not in sessions:
            sessions[session_key] = {'courses': {}, 'venues': {}}
            
        # Extract the course name from the record
        course = record.get('Course')
        # Extract the class that is taking this course
        cls = record.get('Class')
        # Extract the list of venues where this exam will take place
        venues = record.get('Venues', [])
        
        # If this course hasn't been added to this session yet, add its details (Class and Venues)
        if course not in sessions[session_key]['courses']:
            sessions[session_key]['courses'][course] = {'class': cls, 'venues': venues}
            
        # Loop through all the venues assigned to this course
        for venue in venues:
            # Clean up the venue name (convert to uppercase and remove trailing spaces)
            venue = venue.upper().strip()
            # If this is the first course assigned to this venue in this session, initialize an empty list
            if venue not in sessions[session_key]['venues']:
                sessions[session_key]['venues'][venue] = []
            # Add the course to this venue's list so we know which courses are sharing this specific room
            if course not in sessions[session_key]['venues'][venue]:
                sessions[session_key]['venues'][venue].append(course)
                
    # List to store all the final successful seat allocations
    allocations = []
    # List to store warning messages and success reports for the summary file
    summary_lines = []
    
    # Loop through every unique exam session (e.g., 'FRIDAY, APRIL 24 | 8:30 am')
    for session_key, session_data in sessions.items():
        # Dictionary to hold the pool of unallocated students for this specific session
        session_pools = {}
        # Loop through every course scheduled during this session
        for course, c_data in session_data['courses'].items():
            # Find which class is writing this course
            cls = c_data['class']
            # Get the list of all students in that class, and make a copy of it so we can pop (remove) students as we seat them
            session_pools[course] = list(students_by_class.get(cls, []))
            
        # Process every venue scheduled to be used during this session
        for venue, venue_courses in session_data['venues'].items():
            
            # We need to check if the venue listed in the timetable exists in our dimensions file.
            # We remove spaces and convert to uppercase to ensure "TF 1" matches "TF1"
            venue_key = venue.replace(' ', '')
            found_key = None
            
            # Loop through all rooms in our dimensions JSON
            for rk in rooms.keys():
                # If we find an exact match (ignoring spaces/case)
                if rk.upper().replace(' ', '') == venue_key:
                    found_key = rk # Save the exact room name from our dimensions file
                    break
                    
            # If we couldn't find the room's dimensions (e.g., COMP. LAB), we don't know how many seats it has
            if not found_key:
                # Log a warning to the summary and skip assigning students to this specific room
                summary_lines.append(f"WARNING: Venue '{venue}' missing from dimensions. Skipping. (Session: {session_key})")
                continue
                
            # Get the total number of columns available in this room
            cols = rooms[found_key]['cols']
            # Get the total number of rows available in this room
            rows = rooms[found_key]['rows']
            
            # To alternate seating, we need to group the courses in this room into two queues.
            # First, find all the unique Classes that have exams in this room right now
            unique_classes = list(set([session_data['courses'][c]['class'] for c in venue_courses]))
            
            # Queue 1 will sit in odd columns (1, 3, 5...)
            queue1_courses = []
            # Queue 2 will sit in even columns (2, 4, 6...)
            queue2_courses = []
            
            # If there is only 1 class writing in this room
            if len(unique_classes) == 1:
                # Put all courses (usually just 1) into Queue 1. Queue 2 remains empty (leaving empty columns between students)
                queue1_courses = venue_courses
            else:
                # If there are multiple classes sharing the room, we split them in half to prevent students from the same class sitting adjacent
                half = len(unique_classes) // 2
                if half == 0: # Ensure we don't end up with 0 classes in the first half
                    half = 1
                # Grab the first half of the unique classes
                q1_classes = set(unique_classes[:half])
                
                # Loop through all courses assigned to this room
                for c in venue_courses:
                    # If the course's class belongs to the first half, add it to Queue 1
                    if session_data['courses'][c]['class'] in q1_classes:
                        queue1_courses.append(c)
                    # Otherwise, add it to Queue 2
                    else:
                        queue2_courses.append(c)
            
            # Helper function: Finds the next unallocated student from a given queue of courses
            def get_next_student(queue):
                for course in queue:
                    # If there are still students left to seat for this course
                    if session_pools[course]:
                        # Pop (remove and return) the first student from the list
                        return course, session_pools[course].pop(0)
                # If all courses in the queue have seated all their students, return None
                return None, None

            # Now, iterate through every physical seat in the room (row by row, column by column)
            for row in range(1, rows + 1):
                for col in range(1, cols + 1):
                    # Check if the current column is Odd (1, 3, 5, etc.)
                    if col % 2 != 0: 
                        # Get a student from Queue 1 courses
                        course, student = get_next_student(queue1_courses)
                    # Check if the current column is Even (2, 4, 6, etc.)
                    else:            
                        # Get a student from Queue 2 courses
                        course, student = get_next_student(queue2_courses)
                        
                    # If we successfully retrieved a student that needs a seat
                    if student:
                        # Add a new record to our final allocations list with their exact seat coordinates
                        allocations.append({
                            'Date_Time': session_key,
                            'Venue': found_key,
                            'Course': course,
                            'Class': student['Class'],
                            'Name': student['Name'],
                            'ReferenceNumber': student['ReferenceNumber'],
                            'ExamNumber': student['ExamNumber'],
                            'Row': row,
                            'Col': col
                        })
                        
        # After finishing all venues for this session, check if any students were left without seats
        for course, pool in session_pools.items():
            # If the pool still has students in it, it means the assigned venues ran out of capacity
            if pool:
                # Log an OVERFLOW warning with the number of stranded students
                summary_lines.append(f"OVERFLOW: {len(pool)} students unallocated for '{course}' in session '{session_key}'")
            # If the pool is empty, everyone got a seat!
            else:
                # Calculate how many students were successfully seated
                cls = session_data['courses'][course]['class']
                total = len(students_by_class.get(cls, []))
                # Log a SUCCESS message
                summary_lines.append(f"SUCCESS: All {total} students allocated for '{course}' in session '{session_key}'")

    # Finally, open (or create) the seating_allocations.csv file to write the results
    with open('seating_allocations.csv', 'w', newline='', encoding='utf-8') as f:
        # Define the headers (columns) for the CSV file
        writer = csv.DictWriter(f, fieldnames=['Date_Time', 'Venue', 'Course', 'Class', 'Name', 'ReferenceNumber', 'ExamNumber', 'Row', 'Col'])
        # Write the headers to the first row
        writer.writeheader()
        # Write all the seated student records into the file
        writer.writerows(allocations)
        
    # Open (or create) the summary text file to write the warnings/successes
    with open('allocation_summary.txt', 'w', encoding='utf-8') as f:
        # Join all the summary lines with line breaks and save them
        f.write("\n".join(summary_lines))
        
    # Return the total number of students successfully seated across all sessions
    return len(allocations)

if __name__ == "__main__":
    # Run the main function
    count = allocate_rooms()
    # Print the grand total to the console
    print(f"Allocated {count} seats.")
