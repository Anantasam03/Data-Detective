import streamlit as st
import mysql.connector
from datetime import datetime

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Data Entry", page_icon="📝")
st.title("📝 Manual Data Entry")
st.write("Add individual sales records directly to the database without a CSV.")

# --- AUTHENTICATION SYSTEM ---
if "authenticated" not in st.session_state or not st.session_state.authenticated:
    st.warning("🔒 You must be logged in to access this page.")
    st.info("Please go to the main Dashboard page to log in.")
    st.stop()

# --- DATABASE CONNECTION ---
# We reuse the exact same connection logic from our main app
def get_db_connection():
    return mysql.connector.connect(
        host=st.secrets["DB_HOST"],
        user=st.secrets["DB_USER"],
        password=st.secrets["DB_PASSWORD"],
        database=st.secrets["DB_NAME"]
    )

# --- DATA ENTRY FORM ---
# clear_on_submit=True automatically wipes the form clean after a successful save!
with st.form("data_entry_form", clear_on_submit=True):
    st.subheader("New Sale Details")
    
    # We use columns to make the form look neat and compact
    col1, col2 = st.columns(2)
    
    with col1:
        sale_date = st.date_input("Date of Sale", value=datetime.today())
        # A selectbox ensures data consistency (no spelling mistakes in categories!)
        category = st.selectbox(
            "Category", 
            ["Electronics", "Clothing", "Home Goods", "Food & Beverage", "Other"]
        )
        
    with col2:
        # Number input specifically formatted for currency
        revenue = st.number_input("Revenue ($)", min_value=0.0, step=10.0, format="%.2f")
        
    # The submit button that triggers the database save
    submitted = st.form_submit_button("💾 Save Record to Database", type="primary")
    
    if submitted:
        # If revenue is 0, give a quick warning
        if revenue == 0.0:
            st.warning("Please enter a revenue amount greater than $0.")
        else:
            try:
                # Standard SQL Insert command
                conn = get_db_connection()
                cursor = conn.cursor()
                
                sql = "INSERT INTO store_sales (sale_date, category, revenue) VALUES (%s, %s, %s)"
                val = (sale_date, category, revenue)
                
                cursor.execute(sql, val)
                conn.commit()
                
                cursor.close()
                conn.close()
                
                st.success(f"Success! Added ${revenue:,.2f} for {category} on {sale_date}.")
                st.balloons()
                
            except Exception as e:
                st.error(f"Error saving record: {e}")