import openpyxl

file_path = r'c:\Users\soura\OneDrive\Desktop\test\TA-DA-Appolo.xlsm'

try:
    wb = openpyxl.load_workbook(file_path, read_only=True)
    sheet = wb['Sheet1']
    print("Full Header Inspection (Rows 22-28):")
    for r_idx in range(22, 29):
        row = [cell.value for cell in sheet[r_idx]]
        print(f"Row {r_idx}: {row}")
except Exception as e:
    print(f"Error: {e}")
