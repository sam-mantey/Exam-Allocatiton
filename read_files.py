import fitz
import sys

def read_pdf(file_path):
    print(f"--- Reading PDF: {file_path} ---")
    try:
        doc = fitz.open(file_path)
        for i in range(min(5, len(doc))): # Read first 5 pages
            page = doc[i]
            print(f"Page {i+1}:")
            print(page.get_text().strip())
            print("-" * 40)
    except Exception as e:
        print(f"Error reading PDF: {e}")

read_pdf("CoS SEM_1 Final EXAM TIMETABLE-2025-2026.pdf")
