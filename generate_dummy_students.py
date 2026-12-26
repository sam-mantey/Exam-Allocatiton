import json
import random
import string

def load_timetable():
    with open('extracted_timetable.json', 'r') as f:
        return json.load(f)

def generate_students():
    timetable = load_timetable()
    class_max_students = {}
    
    # First, find the maximum number of students per class from the timetable
    for record in timetable:
        cls = record.get("Class", "").strip()
        cand_str = record.get("Candidates", "").strip()
        if not cls:
            continue
            
        try:
            cand = int(cand_str) if cand_str.isdigit() else 0
        except ValueError:
            cand = 0
            
        if cand > class_max_students.get(cls, 0):
            class_max_students[cls] = cand
            
    # Default to at least 50 students if the number was 0 or missing
    for cls in class_max_students:
        if class_max_students[cls] == 0:
            class_max_students[cls] = 50

    students = []
    
    # Common Ghanaian names for realism
    first_names = ["Kwame", "Kofi", "Yaw", "Kojo", "Kwaku", "Kwesi", "Samuel", "Emmanuel", "Daniel", "Michael", "John", "Joseph", "David", "Isaac", "Abigail", "Mary", "Sarah", "Grace", "Ruth", "Esther", "Hannah", "Elizabeth", "Martha", "Rebecca"]
    last_names = ["Mensah", "Osei", "Owusu", "Boateng", "Appiah", "Amoah", "Asante", "Darko", "Danquah", "Agyemang", "Boakye", "Agyapong", "Agyei", "Ofori", "Gyasi", "Arthur", "Baah", "Acheampong"]

    for cls, max_count in class_max_students.items():
        class_students = []
        for i in range(1, max_count + 1):
            name = f"{random.choice(first_names)} {random.choice(last_names)}"
            # Generate random ReferenceNumber (e.g. 20866405)
            ref_num = f"20{random.randint(100000, 999999)}"
            
            class_students.append({
                "Name": name,
                "Class": cls,
                "ReferenceNumber": ref_num
            })
            
        # Sort the students in the class alphabetically by name
        class_students.sort(key=lambda x: x["Name"])
        
        # Pick a random 2-digit prefix for the class and a single admission year suffix
        class_prefix = random.randint(10, 99)
        class_year_suffix = random.choice(["21", "22", "23", "24", "25"])
        
        # Assign ExamNumbers sequentially
        for idx, student in enumerate(class_students, start=1):
            seq_num = f"{idx:03d}"
            student["ExamNumber"] = f"{class_prefix}{seq_num}{class_year_suffix}"
            students.append(student)
            
    return students

if __name__ == "__main__":
    students = generate_students()
    with open('dummy_students.json', 'w') as f:
        json.dump(students, f, indent=4)
    print(f"Generated {len(students)} dummy students.")
