import csv
import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pdfplumber

######################################
# PDF to CSV Conversion
######################################

def convert_pdf_to_csv(pdf_path, csv_path):
    """
    Convert PDF timetable to CSV format using pdfplumber.
    Extracts tables from all pages and writes them to a CSV file.
    """
    print(f"🔄 Converting PDF to CSV...")
    try:
        with pdfplumber.open(pdf_path) as pdf, open(csv_path, "w", newline="", encoding="utf-8") as f_out:
            writer = csv.writer(f_out)
            for page_num, page in enumerate(pdf.pages):
                table = page.extract_table()
                if table:
                    for row in table:
                        writer.writerow(row)
        print(f"✅ PDF successfully converted to CSV: {csv_path}")
        return True
    except FileNotFoundError:
        print(f"❌ Error: PDF file not found: {pdf_path}")
        return False
    except Exception as e:
        print(f"❌ Error converting PDF to CSV: {str(e)}")
        return False

######################################
# Common Functions (Years & Professor)
######################################

def create_empty_timetable():
    """Creates a grid with days (Monday–Friday) as keys and hours 1–9 as subkeys."""
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    return {day: {hr: [] for hr in range(1, 10)} for day in days}

def parse_day_segment(segment):
    """
    Parse a segment from the DAYS/HOURS field.
    For example, "F45" returns ("Friday", [4, 5]) and "Th23" returns ("Thursday", [2, 3]).
    """
    day_map = {"M": "Monday", "T": "Tuesday", "W": "Wednesday", "Th": "Thursday", "F": "Friday"}
    # Check for the two-letter code first.
    if segment.startswith("Th"):
        day = "Thursday"
        hours_part = segment[2:]
    else:
        day_code = segment[0]
        day = day_map.get(day_code, None)
        hours_part = segment[1:]
    if day is None:
        return None, []
    hours = [int(ch) for ch in hours_part if ch.isdigit()]
    return day, hours

def parse_csv_to_entries(filename):
    """
    Parse the CSV into a list of schedule entries.
    Course details (COURSE NO., COURSE TITLE, INSTRUCTOR, ROOM) are inherited from the last
    non-empty row. (Used for Year and Professor timetables.)
    
    Expected CSV columns (0-indexed):
      1: COURSE NO.
      2: COURSE TITLE
      5: INSTRUCTOR-IN-CHARGE/ Instructor
      6: ROOM
      7: DAYS/  HOURS
    """
    entries = []
    with open(filename, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        current_course_no = None
        current_course_title = None
        current_instructor = None
        current_room = None
        for row in reader:
            if not any(row):
                continue
            # If the row has a non-empty COURSE NO., update current course info.
            if len(row) > 1 and row[1].strip() != "":
                current_course_no = row[1].strip()
                current_course_title = row[2].strip() if len(row) > 2 else ""
                current_instructor = row[5].strip() if len(row) > 5 else ""
                current_room = row[6].strip() if len(row) > 6 else ""
            else:
                # Continuation row: update instructor if provided.
                if len(row) > 5 and row[5].strip() != "":
                    current_instructor = row[5].strip()
            # Process the DAYS/HOURS field (assumed at index 7).
            days_hours = row[7].strip() if len(row) > 7 else ""
            if days_hours == "":
                continue
            segments = days_hours.split()
            for seg in segments:
                day, hours = parse_day_segment(seg)
                if day is None or not hours:
                    continue
                for hr in hours:
                    entry = {
                        "course_no": current_course_no,
                        "course_title": current_course_title,
                        "instructor": current_instructor,
                        "room": current_room,
                        "day": day,
                        "hour": hr
                    }
                    entries.append(entry)
    return entries

def get_year_from_course_no(course_no):
    """
    Extract the year from the COURSE NO. string.
    For example, "CS F111" uses the digit immediately after 'F' as the year.
    Returns an integer year or None.
    """
    parts = course_no.split()
    if len(parts) < 2:
        return None
    code = parts[1]  # e.g., "F111"
    if not code.startswith("F") or len(code) < 2:
        return None
    try:
        year = int(code[1])
    except ValueError:
        return None
    return year

def get_department_from_course_no(course_no):
    """
    Return the department code from the COURSE NO.
    For example, "CS F234" returns "CS".
    """
    parts = course_no.split()
    if len(parts) < 1:
        return None
    return parts[0]

def generate_timetable_grid(entries):
    """
    Build a timetable grid (dictionary) from a list of entries.
    The grid has days as keys (Monday–Friday) and within each day keys 1–9 for hours.
    Each cell is a list of entries scheduled at that time.
    """
    timetable = create_empty_timetable()
    for entry in entries:
        day = entry["day"]
        hr = entry["hour"]
        if day in timetable and 1 <= hr <= 9:
            timetable[day][hr].append(entry)
    return timetable

def plot_timetable_with_colors(timetable, title, save_path):
    """
    Plot a timetable grid as a colored chart.
    Days (Monday–Friday) are rows and hours 1–9 are columns.
    Each scheduled entry is drawn as a colored rectangle (with the course no printed),
    and a legend maps each subject (course no – course title) to its color.
    """
    days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    n_days = len(days_order)
    n_hours = 9
    subject_to_color = {}
    subjects = []
    # Collect unique subjects (course_no and course_title) from the grid.
    for day in days_order:
        for hr in range(1, n_hours+1):
            for entry in timetable[day][hr]:
                subj_key = f"{entry['course_no']} - {entry['course_title']}"
                if subj_key not in subject_to_color:
                    subjects.append(subj_key)
    cmap = plt.get_cmap("tab20")
    for i, subj in enumerate(subjects):
        subject_to_color[subj] = cmap(i % 20)
    fig, ax = plt.subplots(figsize=(n_hours+2, n_days+2))
    ax.set_xlim(0, n_hours)
    ax.set_ylim(0, n_days)
    ax.set_xticks([i+0.5 for i in range(n_hours)])
    ax.set_yticks([i+0.5 for i in range(n_days)])
    ax.set_xticklabels([str(i) for i in range(1, n_hours+1)])
    ax.set_yticklabels(days_order)
    ax.invert_yaxis()  # So Monday is at the top.
    for x in range(n_hours+1):
        ax.axvline(x, color='black', lw=1)
    for y in range(n_days+1):
        ax.axhline(y, color='black', lw=1)
    for day in days_order:
        row_idx = days_order.index(day)  # Use direct index instead of reversing
        for hr in range(1, n_hours+1):
            cell_entries = timetable[day][hr]
            if cell_entries:
                count = len(cell_entries)
                cell_height = 1.0 / count
                for j, entry in enumerate(cell_entries):
                    subj_key = f"{entry['course_no']} - {entry['course_title']}"
                    color = subject_to_color.get(subj_key, "white")
                    rect = plt.Rectangle((hr-1, row_idx + j*cell_height), 1, cell_height,
                                         facecolor=color, edgecolor='black')
                    ax.add_patch(rect)
                    ax.text(hr-0.5, row_idx+j*cell_height+cell_height/2,
                            entry['course_no'], ha='center', va='center', fontsize=8, wrap=True)
    legend_patches = [mpatches.Patch(color=color, label=subj)
                      for subj, color in subject_to_color.items()]
    ax.legend(handles=legend_patches, loc='upper left', bbox_to_anchor=(1.02, 1), fontsize=8)
    ax.set_title(title)
    plt.tight_layout()
    plt.savefig(save_path, bbox_inches="tight")
    plt.close()

######################################
# Professor Timetable (Using Inheritance)
######################################

def generate_professor_timetable(csv_file, target_prof, save_path):
    """
    Build a timetable for a professor (using inherited course info).
    Only rows whose effective instructor exactly equals target_prof (case-insensitive) are processed.
    """
    TOTAL_HOURS = 9
    fac_row = 5       # Instructor column index
    hours_row = 7     # DAYS/HOURS column index
    days_order = ["M", "T", "W", "Th", "F"]
    day_names = {"M": "Monday", "T": "Tuesday", "W": "Wednesday", "Th": "Thursday", "F": "Friday"}
    prof_timetable = { d: {hr: [] for hr in range(1, TOTAL_HOURS+1)} for d in days_order }
    
    current_course_no = ""
    current_course_title = ""
    current_instructor = ""
    current_room = ""
    
    with open(csv_file, "r", encoding="utf-8") as f:
        csv_reader = csv.reader(f)
        header = next(csv_reader)
        for row in csv_reader:
            if len(row) > 1 and row[1].strip() != "":
                current_course_no = row[1].strip()
                current_course_title = row[2].strip() if len(row) > 2 else ""
                if len(row) > fac_row and row[fac_row].strip() != "":
                    current_instructor = row[fac_row].strip()
                if len(row) > 6 and row[6].strip() != "":
                    current_room = row[6].strip()
            else:
                if len(row) > fac_row and row[fac_row].strip() != "":
                    current_instructor = row[fac_row].strip()
            if current_instructor.strip().lower() != target_prof.lower():
                continue
            hours_field = row[hours_row].strip() if len(row) > hours_row else ""
            if hours_field == "":
                continue
            segments = hours_field.split()
            for seg in segments:
                for key in days_order:
                    if seg.startswith(key):
                        hours_in_day = seg[len(key):]
                        for ch in hours_in_day:
                            if ch.isdigit():
                                hr = int(ch)
                                if 1 <= hr <= TOTAL_HOURS:
                                    prof_timetable[key][hr].append({
                                        "course_no": current_course_no,
                                        "course_title": current_course_title
                                    })
                        break
    plot_title = f"Timetable for Professor {target_prof.upper()}"
    plot_timetable_for_prof(prof_timetable, plot_title, save_path, TOTAL_HOURS, days_order, day_names)

def plot_timetable_for_prof(timetable, title, save_path, TOTAL_HOURS, days_order, day_names):
    n_days = len(days_order)
    fig, ax = plt.subplots(figsize=(TOTAL_HOURS+2, n_days+2))
    ax.set_xlim(0, TOTAL_HOURS)
    ax.set_ylim(0, n_days)
    ax.set_xticks([i+0.5 for i in range(TOTAL_HOURS)])
    ax.set_yticks([i+0.5 for i in range(n_days)])
    ax.set_xticklabels([str(i) for i in range(1, TOTAL_HOURS+1)])
    ax.set_yticklabels([day_names[d] for d in days_order])
    ax.invert_yaxis()
    for x in range(TOTAL_HOURS+1):
        ax.axvline(x, color='black', lw=1)
    for y in range(n_days+1):
        ax.axhline(y, color='black', lw=1)
    subject_to_color = {}
    subjects = []
    for d in days_order:
        for hr in range(1, TOTAL_HOURS+1):
            for entry in timetable[d][hr]:
                subj_key = f"{entry['course_no']} - {entry['course_title']}"
                if subj_key not in subject_to_color:
                    subjects.append(subj_key)
    cmap = plt.get_cmap("tab20")
    for i, subj in enumerate(subjects):
        subject_to_color[subj] = cmap(i % 20)
    for d in days_order:
        row_idx = days_order.index(d)  # Use direct index instead of reversing
        for hr in range(1, TOTAL_HOURS+1):
            cell_entries = timetable[d][hr]
            if cell_entries:
                count = len(cell_entries)
                cell_height = 1.0 / count
                for j, entry in enumerate(cell_entries):
                    subj_key = f"{entry['course_no']} - {entry['course_title']}"
                    color = subject_to_color.get(subj_key, "white")
                    rect = plt.Rectangle((hr-1, row_idx + j*cell_height), 1, cell_height,
                                         facecolor=color, edgecolor='black')
                    ax.add_patch(rect)
                    ax.text(hr-0.5, row_idx+j*cell_height+cell_height/2,
                            entry['course_no'], ha='center', va='center', fontsize=8, wrap=True)
    legend_patches = [mpatches.Patch(color=color, label=subj)
                      for subj, color in subject_to_color.items()]
    ax.legend(handles=legend_patches, loc='upper left', bbox_to_anchor=(1.02, 1), fontsize=8)
    ax.set_title(title)
    plt.tight_layout()
    plt.savefig(save_path, bbox_inches="tight")
    plt.close()

######################################
# Lab Timetable Code (Using Provided Logic)
######################################

def generate_lab_timetable(csv_file, lab, total_hours=9):
    """
    For a given lab (e.g. "332", "333", "335", or "336"), scan the CSV file.
    Using the provided logic:
      - The room is at column index 6 and DAYS/HOURS at column index 7.
      - When a row’s room field is non-empty, if it does NOT match the target lab, skip that row.
      - Otherwise, parse the HOURS field (e.g. "Th1" or "M34") to extract day and hour.
    For each matching row, an entry is created with course details.
    """
    room_row = 6
    hours_row = 7
    room_filter = [lab]  # Only process rows whose room equals the target lab.
    guide = {"M": "Monday", "T": "Tuesday", "W": "Wednesday", "Th": "Thursday", "F": "Friday"}
    lab_entries = []
    with open(csv_file, "r", encoding="utf-8") as f:
        csv_reader = csv.reader(f)
        next(csv_reader)  # Skip header.
        skip = False
        for row in csv_reader:
            # Check the room field.
            sc = row[room_row].strip() if len(row) > room_row else ""
            if sc != "":
                if sc not in room_filter:
                    skip = True
                else:
                    skip = False
            if skip:
                continue
            # Get course details.
            course_no = row[1].strip() if len(row) > 1 and row[1].strip() != "" else f"Lab {lab}"
            course_title = row[2].strip() if len(row) > 2 else ""
            # Process the HOURS field.
            hours_field = row[hours_row].strip() if len(row) > hours_row else ""
            if hours_field == "":
                continue
            segments = hours_field.split()
            for seg in segments:
                for key in guide:
                    if seg.startswith(key):
                        full_day = guide[key]
                        hours_in_day = seg[len(key):]  # e.g., "34" from "M34"
                        for ch in hours_in_day:
                            if ch.isdigit():
                                hr = int(ch)
                                if 1 <= hr <= total_hours:
                                    lab_entries.append({
                                        "course_no": course_no,
                                        "course_title": course_title,
                                        "day": full_day,
                                        "hour": hr
                                    })
                        break
    return lab_entries

######################################
# Main: Generate All Timetables
######################################

def main():
    # File paths
    pdf_file = r"FD Timetable_First Semester 2025-26_20 08 2025.pdf"
    csv_file = r"timetable.csv"
    
    # Convert PDF to CSV first
    if not convert_pdf_to_csv(pdf_file, csv_file):
        print("❌ Failed to convert PDF to CSV. Exiting...")
        return
    
    # Create output directories.
    year_dir = "Year_Timetables"
    prof_dir = "Professor_Timetables"
    lab_dir = "Lab_Timetables"
    os.makedirs(year_dir, exist_ok=True)
    os.makedirs(prof_dir, exist_ok=True)
    os.makedirs(lab_dir, exist_ok=True)
    
    #################################
    # 1. Year Timetables
    #################################
    entries = parse_csv_to_entries(csv_file)
    year_entries = {1: [], 2: [], 3: [], 4: []}
    for entry in entries:
        if not entry["course_no"]:
            continue
        year = get_year_from_course_no(entry["course_no"])
        if year is None or year not in year_entries:
            continue
        # For year 1, include all courses; for years 2–4, only include courses from the CS department.
        if year == 1:
            year_entries[year].append(entry)
        else:
            dept = get_department_from_course_no(entry["course_no"])
            if dept and dept.upper() == "CS":
                year_entries[year].append(entry)
    for yr, yr_entries in year_entries.items():
        timetable = generate_timetable_grid(yr_entries)
        title = f"Timetable for Year {yr}"
        save_path = os.path.join(year_dir, f"Year_{yr}.png")
        plot_timetable_with_colors(timetable, title, save_path)
        print(f"Saved timetable for Year {yr} at {save_path}")
    
    #################################
    # 2. Professor Timetable
    #################################
    target_prof = "Sujala D Shetty"
    prof_save_path = os.path.join(prof_dir, "SUJALA_D_Shetty.png")
    generate_professor_timetable(csv_file, target_prof, prof_save_path)
    print(f"Saved professor timetable for {target_prof} at {prof_save_path}")
    
    #################################
    # 3. Lab Timetables (for labs 332, 333, 335, 336)
    #################################
    for lab in ["332", "333", "335", "336"]:
        lab_entries = generate_lab_timetable(csv_file, lab, total_hours=9)
        timetable = generate_timetable_grid(lab_entries)
        title = f"Timetable for Lab {lab}"
        save_path = os.path.join(lab_dir, f"Lab_{lab}.png")
        plot_timetable_with_colors(timetable, title, save_path)
        print(f"Saved timetable for Lab {lab} at {save_path}")

if __name__ == "__main__":
    main()
