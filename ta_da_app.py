import streamlit as st
import pandas as pd
import openpyxl
from datetime import datetime
import os
from io import BytesIO
from vision_engine import extract_bill_details

# --- Page Config ---
st.set_page_config(page_title="Insy TA/DA Assistant", page_icon="✈️", layout="wide")

# --- Load Custom CSS ---
def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

if os.path.exists("style.css"):
    local_css("style.css")

# --- Helper Functions ---
def update_excel_with_data(df, year, month, identity_info):
    template_path = "TA-DA-Appolo.xlsm"
    
    if not os.path.exists(template_path):
        st.error(f"Template {template_path} not found!")
        return None

    wb = openpyxl.load_workbook(template_path, keep_vba=True)
    sheet = wb.active

    def safe_write(cell_addr, value):
        try:
            cell = sheet[cell_addr]
            if not isinstance(cell, openpyxl.cell.cell.MergedCell):
                cell.value = value
        except:
            pass

    # Update Header Info
    safe_write('C3', identity_info.get('name'))
    safe_write('C4', identity_info.get('designation'))
    safe_write('C5', identity_info.get('id'))

    # Inject Monthly Data (Columns B to O) - Sequential Rows
    current_row = 8
    for _, row in df.iterrows():
        try:
            day_val = int(row['Day'])
            month_val = int(row.get('Month', month))
            year_val = int(row.get('Year', year))
            
            if current_row > 100: break

            # Column B: Date
            try:
                dt = datetime(year_val, month_val, day_val)
                cell_b = sheet[f'B{current_row}']
                cell_b.value = dt
                cell_b.number_format = 'DD-MM-YYYY'
            except Exception as e:
                print(f"Error writing date: {e}")

            # Mapping B-O columns
            safe_write(f'C{current_row}', row['From'])
            safe_write(f'D{current_row}', row['Mid Stop'])
            safe_write(f'E{current_row}', row['To Final'])
            
            # Logic based on Bill Type and Vehicle
            v_type = str(row.get('Vehicle', '')).strip().lower()
            
            # Reset columns to avoid stale data
            for col in ['F', 'G', 'I', 'J', 'K', 'L', 'M', 'N', 'O']:
                safe_write(f'{col}{current_row}', None)
            
            # 1. Rent always goes to F
            safe_write(f'F{current_row}', row.get('Rent'))
            
            # 2. Food always goes to G
            safe_write(f'G{current_row}', row.get('Food'))
            
            # 3. Travel logic
            if v_type in ['bike', 'car']:
                # Personal Vehicle: Columns I, J, K
                safe_write(f'I{current_row}', row.get('Rate'))
                safe_write(f'J{current_row}', row.get('Distance'))
                safe_write(f'K{current_row}', row.get('Vehicle Amt'))
                safe_write(f'H{current_row}', row['Vehicle'].upper())
            elif v_type in ['auto', 'taxi', 'bus', 'train']:
                # Local Transport: Columns M, N
                safe_write(f'H{current_row}', None)
                safe_write(f'M{current_row}', row.get('Local Mode') or row['Vehicle'].capitalize())
                safe_write(f'N{current_row}', row.get('Local Amt') or row.get('Vehicle Amt'))
            
            safe_write(f'L{current_row}', row['Tickets'])
            safe_write(f'O{current_row}', row['Other'])
            
            current_row += 1
        except Exception as e:
            print(f"Error in row loop: {e}")
            continue

    virtual_workbook = BytesIO()
    wb.save(virtual_workbook)
    return virtual_workbook.getvalue()

def clean_val(val, default=0.0):
    if val is None or str(val).strip() == "": return default
    if isinstance(val, (int, float)): return float(val)
    digits = "".join([c for c in str(val) if c.isdigit() or c == '.'])
    try:
        return float(digits)
    except:
        return default

# --- App UI ---
st.title("✈️ Insy TA/DA Assistant")
st.markdown("Automated 14-Column Reporting for Apollo Computers")

# Sidebar
with st.sidebar:
    st.header("👤 Employee Profile")
    emp_name = st.text_input("Full Name", value="Sourav")
    emp_id = st.text_input("Employee ID / Code")
    emp_desig = st.text_input("Designation")
    
    st.divider()
    st.header("📅 Report Period")
    report_month = st.selectbox("Month", range(1, 13), index=datetime.now().month - 1)
    report_year = st.number_input("Year", min_value=2024, max_value=2030, value=2026)

if 'trips' not in st.session_state:
    st.session_state.trips = []
if 'ai_scan' not in st.session_state:
    st.session_state.ai_scan = None

# AI Section
st.subheader("📸 AI Bill Scanner")
uploaded_file = st.file_uploader("Upload bill for automatic extraction", type=['png', 'jpg', 'jpeg'])

if uploaded_file and st.button("🔍 Scan with AI"):
    with st.spinner("AI is analyzing all bill fields..."):
        image_bytes = uploaded_file.read()
        res = extract_bill_details(None, image_bytes)
        if "error" in res:
            st.error(f"Scan failed: {res['error']}")
        else:
            st.session_state.ai_scan = res

if st.session_state.ai_scan:
    st.info("✅ Scan complete! Review and adjust the extracted details.")
    s = st.session_state.ai_scan
    b_type = s.get("bill_type") or "Journey"
    
    # Header: Bill Type & Date
    st.markdown("### 📝 Step 1: Bill & Date")
    c1, c2, c3, c4 = st.columns(4)
    with c1: ai_btype = st.selectbox("Bill Type", ["Journey", "Food"], index=0 if b_type == "Journey" else 1)
    with c2: ai_day = st.number_input("Day", value=int(s.get("day") or 1), min_value=1, max_value=31)
    with c3: ai_month = st.selectbox("Month", range(1, 13), index=int(s.get("month") or report_month) - 1)
    with c4: ai_year = st.number_input("Year", value=int(s.get("year") or report_year))

    # Details based on Type
    if ai_btype == "Journey":
        st.markdown("### 🚗 Step 2: Journey Details")
        r1_c1, r1_c2, r1_c3 = st.columns(3)
        with r1_c1: ai_from = st.text_input("From Location", value=s.get("from_loc") or "")
        with r1_c2: ai_mid = st.text_input("Mid Stop", value=s.get("mid_stop") or "")
        with r1_c3: ai_to = st.text_input("Final Destination", value=s.get("final_dest") or s.get("purpose") or "")

        r2_c1, r2_c2, r2_c3, r2_c4 = st.columns(4)
        with r2_c1: ai_vehicle = st.selectbox("Vehicle Type", ["Bike", "Car", "Auto", "Taxi", "Bus", "Train"], 
                                               index=["Bike", "Car", "Auto", "Taxi", "Bus", "Train"].index(s.get("vehicle_type") if s.get("vehicle_type") in ["Bike", "Car", "Auto", "Taxi", "Bus", "Train"] else "Taxi"))
        
        # Decide which amount fields to show/enable
        is_personal = ai_vehicle in ["Bike", "Car"]
        
        with r2_c2: ai_rate = st.number_input("Usage Rate (Rs/KM)", value=float(clean_val(s.get("rate_per_km"))), disabled=not is_personal)
        with r2_c3: ai_dist = st.number_input("Distance (KM)", value=float(clean_val(s.get("distance"))), disabled=not is_personal)
        with r2_c4: 
            # If Auto/Taxi, this is Local Amt, if Bike/Car it's Vehicle Amt
            v_amt_val = float(clean_val(s.get("amount") or s.get("local_amt")))
            ai_v_amt = st.number_input("Vehicle/Local Amt (Rs)", value=v_amt_val)

        # Other Travel
        r3_c1, r3_c2, r3_c3 = st.columns(3)
        with r3_c1: ai_ticket = st.number_input("Air/Train Ticket (Rs)", value=float(clean_val(s.get("ticket_amt"))))
        with r3_c2: ai_l_mode = st.text_input("Local Transp. Mode (if any)", value=s.get("local_mode") or ("" if is_personal else ai_vehicle))
        with r3_c3: ai_other = st.number_input("Other Expenses (Rs)", value=0.0)
        
        # Set values for adding to list
        confirm_food = 0.0
        confirm_rent = 0.0
        confirm_v_amt = ai_v_amt if is_personal else 0.0
        confirm_l_amt = ai_v_amt if not is_personal else 0.0
        confirm_l_mode = ai_l_mode
        
    else: # Food
        st.markdown("### 🍴 Step 2: Food & Room Details")
        r1_c1, r1_c2, r1_c3 = st.columns(3)
        with r1_c1: ai_food = st.number_input("Fooding Amt (Rs)", value=float(clean_val(s.get("amount") or s.get("food_amt"))))
        with r1_c2: ai_rent = st.number_input("Room Rent (Rs)", value=float(clean_val(s.get("rent_amt"))))
        with r1_c3: ai_purpose = st.text_input("Purpose/Remarks", value=s.get("purpose") or "Fooding")
        
        # Journey fields set to empty
        ai_from = ai_mid = ai_to = ""
        ai_vehicle = "Taxi"
        ai_rate = ai_dist = 0.0
        ai_ticket = ai_other = 0.0
        confirm_v_amt = 0.0
        confirm_l_amt = 0.0
        confirm_l_mode = ""
        confirm_food = ai_food
        confirm_rent = ai_rent

    if st.button("➕ Confirm and Add to Monthly List"):
        st.session_state.trips.append({
            "Day": ai_day, "Month": ai_month, "Year": ai_year,
            "From": ai_from, "Mid Stop": ai_mid, "To Final": ai_to, 
            "Rent": confirm_rent, "Food": confirm_food, "Vehicle": ai_vehicle, "Rate": ai_rate, 
            "Distance": ai_dist, "Vehicle Amt": confirm_v_amt, "Tickets": ai_ticket,
            "Local Mode": confirm_l_mode, "Local Amt": confirm_l_amt, "Other": ai_other
        })
        st.session_state.ai_scan = None
        st.rerun()

st.divider()

# Manual Entry
st.subheader("✍️ Manual Entry (All 14 Columns)")
m_c1, m_c2, m_c3, m_c4 = st.columns(4)
with m_c1: m_day = st.number_input("(1) Day ", min_value=1, max_value=31, value=1)
with m_c2: m_month = st.selectbox("Month ", range(1, 13), index=report_month - 1)
with m_c3: m_year = st.number_input("Year ", min_value=2024, max_value=2030, value=report_year)
with m_c4: m_from = st.text_input("(2) From Location ")

m2_c1, m2_c2, m2_c3, m2_c4 = st.columns(4)
with m2_c1: m_mid = st.text_input("(3) Mid Stop  ")
with m2_c2: m_to = st.text_input("(4) Final To  ")
with m2_c3: m_rent = st.number_input("(5) Rent Exp ", min_value=0.0, value=0.0)
with m2_c4: m_food = st.number_input("(6) Food Exp ", min_value=0.0, value=0.0)

m3_c1, m3_c2, m3_c3, m3_c4 = st.columns(4)
with m3_c1: m_vehicle = st.selectbox("(7) Vehicle  ", ["Bike", "Car", "Auto", "Taxi", "Bus", "Train"])
with m3_c2: m_rate = st.number_input("(8) Usage Rate  ", min_value=0.0, value=0.0)
with m3_c3: m_dist = st.number_input("(9) Distance  ", min_value=0.0, value=0.0)
with m3_c4: m_v_amt = st.number_input("Vehicle/Total Amt ", min_value=0.0, value=0.0)

m4_c1, m4_c2, m4_c3 = st.columns(3)
with m4_c1: m_ticket = st.number_input("(11) Ticket Cost  ", min_value=0.0, value=0.0)
with m4_c2: m_l_mode = st.text_input("(12) Local Mode (if any) ")
with m4_c3: m_l_amt = st.number_input("(13) Local Amt  ", min_value=0.0, value=0.0)
with st.container():
     m_other = st.number_input("(14) Other Exp ", min_value=0.0, value=0.0)

if st.button("➕ Add Manual Trip Entry"):
    is_personal = m_vehicle in ["Bike", "Car"]
    st.session_state.trips.append({
        "Day": m_day, "Month": m_month, "Year": m_year,
        "From": m_from, "Mid Stop": m_mid, "To Final": m_to,
        "Rent": m_rent, "Food": m_food, "Vehicle": m_vehicle, 
        "Rate": m_rate if is_personal else 0.0,
        "Distance": m_dist if is_personal else 0.0, 
        "Vehicle Amt": m_v_amt if is_personal else 0.0, 
        "Tickets": m_ticket,
        "Local Mode": m_l_mode or ("" if is_personal else m_vehicle), 
        "Local Amt": m_l_amt or (0.0 if is_personal else m_v_amt), 
        "Other": m_other
    })
    st.success("Entry added to list.")
    st.rerun()


# Final List & Export
if st.session_state.trips:
    st.divider()
    st.subheader("📋 Your Monthly Entries")
    df = pd.DataFrame(st.session_state.trips).sort_values("Day")
    st.dataframe(df, use_container_width=True)
    
    if st.button("🗑️ Clear List"):
        st.session_state.trips = []
        st.rerun()
    
    if st.button("🚀 Download Excel Report"):
        info = {'name': emp_name, 'id': emp_id, 'designation': emp_desig}
        xl = update_excel_with_data(df, report_year, report_month, info)
        if xl:
            st.download_button("📂 Get TA-DA Report (.xlsm)", data=xl, file_name=f"TA_DA_Report_{emp_name}.xlsm")
            st.balloons()
else:
    st.info("Start by scanning a bill or entering data manually.")
