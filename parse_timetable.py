import fitz
import json
import re

def parse_timetable(pdf_path):
    doc = fitz.open(pdf_path)
    records = []
    
    current_day = None
    current_time = None
    
    day_pattern = re.compile(r'(MONDAY|TUESDAY|WEDNESDAY|THURSDAY|FRIDAY|SATURDAY|SUNDAY)', re.IGNORECASE)
    time_pattern = re.compile(r'\d{1,2}\.\d{2}\s*[ap]m\s*-\s*\d{1,2}\.\d{2}\s*[ap]m', re.IGNORECASE)
    
    for page_num, page in enumerate(doc):
        try:
            tabs = page.find_tables()
            if not tabs.tables:
                continue
                
            for tab in tabs.tables:
                extracted = tab.extract()
                
                for row in extracted:
                    if not row or len(row) < 8:
                        continue
                        
                    day = row[0]
                    time = row[1]
                    course = row[2]
                    class_name = row[4]
                    cand = row[5]
                    print_count = row[6]
                    venue = row[7]
                    
                    if day and isinstance(day, str):
                        if day_pattern.search(day):
                            current_day = day.strip().replace('\n', ' ')
                            
                    if time and isinstance(time, str):
                        if time_pattern.search(time):
                            current_time = time.strip().replace('\n', ' ')
                            
                    if course and isinstance(course, str) and course.strip() and class_name and isinstance(class_name, str) and class_name.strip():
                        c_str = course.strip().replace('\n', ' ')
                        if c_str == "" or "COURSE NO" in c_str or "SESSION" in c_str:
                            continue
                            
                        v_str = venue.strip().replace('\n', '') if venue and isinstance(venue, str) else ""
                        cl_str = class_name.strip().replace('\n', '')
                        cand_str = cand.strip().replace('\n', '') if cand and isinstance(cand, str) else ""
                        print_str = print_count.strip().replace('\n', '') if print_count and isinstance(print_count, str) else ""
                        
                        venues_list = [v.strip() for v in v_str.split('/') if v.strip()]
                        
                        records.append({
                            "Date": current_day,
                            "Time": current_time,
                            "Course": c_str,
                            "Class": cl_str,
                            "Candidates": cand_str,
                            "To_Print": print_str,
                            "Venues": venues_list
                        })
        except Exception as e:
            print(f"Error on page {page_num}: {e}")
            
    return records

if __name__ == "__main__":
    records = parse_timetable("CoS SEM_1 Final EXAM TIMETABLE-2025-2026.pdf")
    print(f"Total records found: {len(records)}")
    for r in records[:10]:
        print(r)
    
    with open("extracted_timetable.json", "w") as f:
        json.dump(records, f, indent=4)
