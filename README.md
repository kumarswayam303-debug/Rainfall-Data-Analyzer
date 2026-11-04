# Rainfall Data Analyzer

**Project No.:** 15  
**Language:** Python 3  
**Libraries:** NumPy, Pandas, Matplotlib

## Features
- Reads monthly rainfall from a CSV file.
- Calculates total, average, maximum, minimum and population standard deviation.
- Identifies heavy-rainfall months (strictly greater than 200 mm).
- Compares each month's rainfall with the average.
- Skips invalid months, non-numeric values, and negative rainfall values with a clear reason.
- Creates `monthly_rainfall.png` (bar chart) and `rainfall_trend.png` (line chart).

## Requirements
Python 3.9 or newer is recommended.

Install dependencies:
```bash
python -m pip install -r requirements.txt
```

## Run
Keep `rainfall_analyzer.py` and `rain.csv` in the same folder, then run:
```bash
python rainfall_analyzer.py
```

You can also pass a different CSV file:
```bash
python rainfall_analyzer.py path/to/your_rain.csv
```

Choose from the menu:
1. Display statistics
2. Compare months and generate charts
3. Display statistics and generate charts
4. Exit

## CSV format
Use two columns named `Month` and `Rainfall`. Rainfall is measured in millimetres.

```csv
Month,Rainfall
Jun,150
Jul,300
Aug,250
```

Full month names and common abbreviations are accepted. Multiple rows for the same month are added together for monthly comparison and charts. The overall statistics use every valid input row.

## Expected result for the sample
- Total: 700.00 mm
- Mean: 233.33 mm
- Maximum: Jul (300.00 mm)
- Minimum: Jun (150.00 mm)
- Population standard deviation: 62.36 mm
- Heavy-rainfall months (>200 mm): Jul, Aug


## Notes
- Standard deviation uses NumPy's population standard deviation (`np.std`, `ddof=0`), as required.
- The heavy-rainfall condition is strictly `> 200 mm`; exactly 200 mm is not classified as heavy.
- Invalid data rows are skipped, not treated as zero.

Project Mentor
Mentored by: Mr. Satyaprakash Sethy
GitHub: @SATYAPRAKASHSETHY
Role: Python Mentor / Technical Guide
