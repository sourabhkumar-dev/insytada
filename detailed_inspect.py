import openpyxl

wb = openpyxl.load_workbook("TA-DA-Appolo.xlsm", data_only=True)
ws = wb.active

def get_row_as_list(r):
    return [ws.cell(row=r, column=c).value for c in range(1, 17)]

print("Row 7:", get_row_as_list(7))
print("Row 8:", get_row_as_list(8))
print("Row 28:", get_row_as_list(28))

# Check if Column B is merged
cell_b8 = ws.cell(row=8, column=2)
print(f"Cell B8 type: {type(cell_b8)}")
print(f"Is B8 merged? {any(cell_b8.coordinate in m for m in ws.merged_cells)}")
