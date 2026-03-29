import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Data Detective Dashboard", page_icon="📊", layout="wide")
st.title("📊 The Data Detective")
st.write("Upload your raw sales CSV, save it to MySQL, and visualize the trends!")

# --- AUTHENTICATION SYSTEM ---
# 1. Initialize the session state for authentication
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

# 2. The Login Screen
if not st.session_state.authenticated:
    st.title("🔒 Login Required")
    st.write("Please enter your credentials to access the Data Detective.")
    
    # Use a form so the page doesn't refresh until they click "Login"
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password") # Hides the text as they type!
        submit_button = st.form_submit_button("Login", type="primary")
        
        if submit_button:
            if username == st.secrets["APP_USERNAME"] and password == st.secrets["APP_PASSWORD"]:
                st.session_state.authenticated = True
                st.success("Login successful!")
                st.rerun() # Refresh the page to show the dashboard
            else:
                st.error("Incorrect username or password. Please try again.")
    
    # 3. THE MAGIC COMMAND: Stop reading the file if not authenticated
    st.stop() 

# ==========================================
# IF THEY REACH THIS POINT, THEY ARE LOGGED IN
# ==========================================

# Add a logout button to the sidebar
with st.sidebar:
    st.write(f"👤 Logged in as: **{st.secrets['APP_USERNAME']}**")
    if st.button("🚪 Logout"):
        st.session_state.authenticated = False
        st.rerun()
    st.divider()

# --- DATABASE CONNECTION & FUNCTIONS ---
def get_db_connection():
    return mysql.connector.connect(
        host=st.secrets["DB_HOST"],
        user=st.secrets["DB_USER"],
        password=st.secrets["DB_PASSWORD"],
        database=st.secrets["DB_NAME"]
    )

def fetch_data():
    """Fetches all sales data from the MySQL database."""
    conn = get_db_connection()
    df = pd.read_sql("SELECT * FROM store_sales", conn)
    conn.close()
    return df

def clear_database():
    """Deletes all records from the database to start fresh."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("TRUNCATE TABLE store_sales") # Truncate is a faster way to empty a table
    conn.commit()
    cursor.close()
    conn.close()

# --- SIDEBAR: UPLOAD & RESET ---
with st.sidebar:
    st.header("📁 Data Management")
    uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])
    
    if uploaded_file is not None:
        df_new = pd.read_csv(uploaded_file)
        if st.button("💾 Save to Database"):
            conn = get_db_connection()
            cursor = conn.cursor()
            for index, row in df_new.iterrows():
                sql = "INSERT INTO store_sales (sale_date, category, revenue) VALUES (%s, %s, %s)"
                val = (row['Date'], row['Category'], row['Revenue'])
                cursor.execute(sql, val)
            conn.commit()
            cursor.close()
            conn.close()
            st.success("Data successfully saved to MySQL!")
            st.rerun()
            
    # Reset Database Button
    st.divider()
    if st.button("⚠️ Clear All Data", type="primary"):
        clear_database()
        st.success("Database cleared!")
        st.rerun()

    st.divider()

# --- MAIN DASHBOARD AREA ---
try:
    # 1. Fetch data from the database
    db_data = fetch_data()
    
    if db_data.empty:
        st.info("No data in the database yet. Please upload a CSV file from the sidebar!")
    else:
        # 2. Convert SQL date column
        db_data['sale_date'] = pd.to_datetime(db_data['sale_date']).dt.date
        
        # --- SIDEBAR: FILTERS ---
        with st.sidebar:
            st.header("🔍 Filter Data")
            
            min_date = db_data['sale_date'].min()
            max_date = db_data['sale_date'].max()
            date_selection = st.date_input(
                "Select Date Range:",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date
            )
            
            unique_categories = db_data['category'].unique().tolist()
            category_selection = st.multiselect(
                "Select Categories:",
                options=unique_categories,
                default=unique_categories
            )
            
        # 3. Apply Filters
        if len(date_selection) == 2: 
            start_date, end_date = date_selection
            mask = (db_data['sale_date'] >= start_date) & \
                   (db_data['sale_date'] <= end_date) & \
                   (db_data['category'].isin(category_selection))
            filtered_data = db_data.loc[mask]
        else:
            mask = db_data['category'].isin(category_selection)
            filtered_data = db_data.loc[mask]

        # 4. Draw the Dashboard
        if filtered_data.empty:
            st.warning("No sales found for this specific filter combination.")
        else:
            # --- NEW: TOP SUMMARY METRICS ---
            st.subheader("💡 Key Performance Indicators")
            
            # Calculate our numbers using Pandas
            total_revenue = filtered_data['revenue'].sum()
            total_sales = len(filtered_data)
            
            # Find the top category (Group by category, sum revenue, and grab the highest)
            top_category = filtered_data.groupby('category')['revenue'].sum().idxmax()
            top_category_revenue = filtered_data.groupby('category')['revenue'].sum().max()

            # Display them side-by-side using Streamlit columns
            m1, m2, m3 = st.columns(3)
            
            with m1:
                # The `st.metric` function makes big, beautiful numbers
                st.metric(label="Total Revenue", value=f"${total_revenue:,.2f}")
            with m2:
                st.metric(label="Total Transactions", value=total_sales)
            with m3:
                st.metric(label="Top Category", value=top_category, delta=f"${top_category_revenue:,.2f}")

            st.divider()
            
            # --- CHARTS ---
            st.subheader(f"📈 Business Overview")
            col1, col2 = st.columns(2)
            
            with col1:
                category_data = filtered_data.groupby('category')['revenue'].sum().reset_index()
                fig_pie = px.pie(category_data, names='category', values='revenue', hole=0.4, title="Revenue by Category")
                st.plotly_chart(fig_pie, use_container_width=True)
                
            with col2:
                date_data = filtered_data.groupby('sale_date')['revenue'].sum().reset_index()
                fig_bar = px.bar(date_data, x='sale_date', y='revenue', color='revenue', title="Revenue Over Time")
                st.plotly_chart(fig_bar, use_container_width=True)
                
            st.subheader("🗄️ Raw Database Records")
            st.dataframe(filtered_data, use_container_width=True)

except Exception as e:
    st.error(f"Error loading dashboard: {e}")