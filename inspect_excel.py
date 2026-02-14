import openpyxl

wb = openpyxl.load_workbook("TA-DA-Appolo.xlsm", data_only=True)
for sheet_name in wb.sheetnames:
    print(f"\n--- Sheet: {sheet_name} ---")
    ws = wb[sheet_name]
    
    # Check Headers (Rows 1 to 28)
    print("\nHeader Area (Rows 1-28):")
    for row in range(1, 29):
        row_data = [f"{openpyxl.utils.get_column_letter(col)}: {ws.cell(row=row, column=col).value}" for col in range(1, 15) if ws.cell(row=row, column=col).value]
        if row_data:
            print(f"Row {row}: {row_data}")
            
    # Check Table Structure (Row 28)
    print("\nTable Header (Row 28):")
    row_28 = [f"{openpyxl.utils.get_column_letter(col)}: {ws.cell(row=28, column=col).value}" for col in range(1, 15)]
    print(f"Row 28: {row_28}")
