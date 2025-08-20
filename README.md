# Basic Timetable Busy Slots Generator

A Python-based timetable generator that extracts course scheduling data from PDF files and creates visual timetables for different academic years, professors, and lab rooms.

## 🚀 Features

- **PDF to CSV Conversion**: Automatically extracts timetable data from PDF files using `pdfplumber`
- **Multi-Type Timetables**: Generates timetables for:
  - Different academic years (Year 1-4)
  - Individual professors
  - Laboratory rooms
- **Visual Output**: Creates color-coded PNG timetables with legends
- **Smart Filtering**: 
  - Year 1: All courses
  - Year 2-4: CS department courses only
  - Lab-specific schedules
- **Organized Output**: Automatically creates separate directories for each timetable type

## 📋 Requirements

- Python 3.7+
- Required packages (install with `pip install -r requirements.txt`):
  - matplotlib>=3.5.0
  - pdfplumber>=0.9.0

## 🔧 Installation

1. Clone the repository:
```bash
git clone https://github.com/AakarM1/Basic-Timetable-Busy-Slots-Generator.git
cd Basic-Timetable-Busy-Slots-Generator
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## 📖 Usage

1. Place your PDF timetable file in the root directory and update the filename in `main.py`:
```python
pdf_file = r"your_timetable_file.pdf"
```

2. Run the generator:
```bash
python main.py
```

3. Check the generated outputs in:
   - `Year_Timetables/` - Academic year timetables
   - `Professor_Timetables/` - Individual professor schedules
   - `Lab_Timetables/` - Laboratory room schedules

## 📁 Project Structure

```
Basic-Timetable-Busy-Slots-Generator/
├── main.py                    # Main script
├── requirements.txt           # Python dependencies
├── README.md                 # Project documentation
├── timetable.csv            # Generated CSV from PDF
├── FD Timetable_*.pdf       # Source PDF file
├── Year_Timetables/         # Generated year-wise timetables
├── Professor_Timetables/    # Generated professor timetables
└── Lab_Timetables/         # Generated lab timetables
```

## 🎯 How It Works

### 1. PDF Processing
The script uses `pdfplumber` to extract table data from PDF files and converts it to CSV format for easier processing.

### 2. Data Parsing
- Parses course codes to determine academic year (e.g., "CS F111" → Year 1)
- Extracts day/time information (e.g., "M34 T12" → Monday hours 3,4 and Tuesday hours 1,2)
- Handles multi-instructor courses and lab sections

### 3. Timetable Generation
- Creates color-coded visual timetables using matplotlib
- Each subject gets a unique color with a legend
- Supports multiple classes in the same time slot
- Days run from Monday to Friday (rows) with hours 1-9 (columns)

### 4. Smart Filtering
- **Year 1**: Includes all departments (comprehensive foundation courses)
- **Year 2-4**: Filters for CS department courses only
- **Professors**: Tracks instructor assignments across courses
- **Labs**: Filters by specific room numbers (332, 333, 335, 336)

## 📊 Output Examples

### Year Timetables
- `Year_1.png` - All foundation courses for first-year students
- `Year_2.png` - CS courses for second-year students
- `Year_3.png` - CS courses for third-year students
- `Year_4.png` - CS courses for fourth-year students

### Professor Timetables
- Individual schedules showing all classes taught by specific professors
- Example: `SUJALA_D_Shetty.png`

### Lab Timetables
- Room-specific schedules for laboratories
- Examples: `Lab_332.png`, `Lab_333.png`, etc.

## ⚙️ Customization

### Modify Target Professor
```python
target_prof = "Your Professor Name"
```

### Add More Labs
```python
for lab in ["332", "333", "335", "336", "new_lab_number"]:
```

### Adjust Year Filtering
Modify the department filtering logic in the year timetables section:
```python
if year == 1:
    year_entries[year].append(entry)
else:
    dept = get_department_from_course_no(entry["course_no"])
    if dept and dept.upper() == "YOUR_DEPARTMENT":
        year_entries[year].append(entry)
```

## 🎨 Visual Features

- **Color-coded subjects**: Each course gets a unique color
- **Readable legends**: Subject codes and full names
- **Grid layout**: Clear day/hour organization
- **Multiple entries**: Handles scheduling conflicts gracefully
- **High-quality output**: PNG format suitable for printing/sharing

## 🔧 Troubleshooting

### Common Issues

1. **PDF not found**: Ensure the PDF filename matches exactly in `main.py`
2. **Empty timetables**: Check if course codes follow the expected format (e.g., "DEPT F###")
3. **Missing dependencies**: Run `pip install -r requirements.txt`

### Course Code Format
The script expects course codes in the format: `DEPARTMENT F###`
- Example: "CS F111", "MATH F113", "BIO F101"
- The digit after 'F' determines the academic year

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📧 Contact

Created by [@AakarM1](https://github.com/AakarM1)

---

⭐ If you found this project helpful, please give it a star!
