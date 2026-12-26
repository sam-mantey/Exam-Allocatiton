import fitz

doc = fitz.open("CoS SEM_1 Final EXAM TIMETABLE-2025-2026.pdf")
page = doc[0]

try:
    tabs = page.find_tables()
    if tabs.tables:
        print(f"Found {len(tabs.tables)} tables")
        for i, row in enumerate(tabs[0].extract()):
            print(row)
            if i > 25:
                break
    else:
        print("No tables found by PyMuPDF")
except Exception as e:
    print(f"Error finding tables: {e}")
