import pandas as pd
from ta_da_app import update_excel_with_data
import openpyxl
import os

# Create dummy data with same day entries
data = {
    "Day": [5, 5, 12],
    "Month": [2, 2, 4],
    "Year": [2026, 2026, 2026],
    "From": ["Loc A", "Loc B", ""],
    "Mid Stop": ["", "", ""],
    "To Final": ["Loc B", "Loc C", ""],
    "Rent": [0.0, 0.0, 0.0],
    "Food": [0.0, 0.0, 250.0],
    "Vehicle": ["Auto", "Taxi", "Bus"],
    "Rate": [0.0, 0.0, 0.0],
    "Distance": [5.0, 10.0, 0.0],
    "Vehicle Amt": [100.0, 200.0, 0.0],
    "Tickets": [0.0, 0.0, 0.0],
    "Local Mode": ["Auto", "Taxi", ""],
    "Local Amt": [100.0, 200.0, 0.0],
    "Other": [0.0, 0.0, 0.0]
}
df = pd.DataFrame(data)
info = {'name': 'Test User', 'id': 'E123', 'designation': 'Manager'}

# Run update
xl_bytes = update_excel_with_data(df, 2026, 4, info)

if xl_bytes:
    with open("test_output_v3.xlsm", "wb") as f:
        f.write(xl_bytes)
    
    # Verify content
    wb = openpyxl.load_workbook("test_output_v3.xlsm", data_only=True)
    ws = wb.active
    
    # Entry 1 (Day 5) -> Row 8
    print(f"Row 8 Date: {ws['B8'].value}, Local Mode: {ws['M8'].value}, Amt: {ws['N8'].value}")
    
    # Entry 2 (Day 5) -> Row 9
    print(f"Row 9 Date: {ws['B9'].value}, Local Mode: {ws['M9'].value}, Amt: {ws['N9'].value}")
    
    # Entry 3 (Day 12) -> Row 10
    print(f"Row 10 Date: {ws['B10'].value}, Food: {ws['G10'].value}")
    
    if ws['M8'].value == "Auto" and ws['M9'].value == "Taxi":
        print("SUCCESS: Sequential row filling verified!")
    else:
        print(f"VERIFY: M8={ws['M8'].value}, M9={ws['M9'].value}")
else:
    print("FAILED: No Excel bytes generated.")
