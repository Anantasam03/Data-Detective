# 📊 The Data Detective: Retail Sales Dashboard

The Data Detective is a secure, multi-page web application built with Python and Streamlit. It serves as an interactive analytics dashboard that allows users to upload raw sales data, store it securely in a MySQL database, and visualize key performance indicators (KPIs) through dynamic Plotly charts.

The application is protected by a custom authentication system and includes a dedicated page for manual data entry.

## ✨ Features

- **🔐 Secure Authentication:** The entire dashboard is locked behind a custom login screen.
- **📁 Automated Data Ingestion:** Upload a raw CSV file and automatically parse and inject the data into a MySQL database.
- **📝 Manual Data Entry:** A dedicated multi-page form to add individual sales records directly to the database.
- **📈 Interactive Visualizations:** Built with Plotly to provide hoverable, zoomable pie charts and bar graphs.
- **🔍 Dynamic Filtering:** Filter the entire dashboard's data in real-time by Date Range and Sales Category.
- **💡 Real-Time Metrics:** KPI cards that instantly recalculate Total Revenue, Transactions, and Top Categories based on active filters.
- **🧹 Database Management:** A built-in utility to truncate the database and start fresh.

## 🛠️ Technology Stack

- **Frontend/Framework:** [Streamlit](https://streamlit.io/)
- **Data Manipulation:** Pandas
- **Data Visualization:** Plotly Express
- **Database:** MySQL (`mysql-connector-python`)

## 📂 Project Structure

```text
ai-chat-bot/
│
├── .streamlit/
│   └── secrets.toml         # Secure credentials (ignored by Git)
│
├── pages/
│   └── Data_Entry.py        # Manual entry form page
│
├── Dashboard.py             # Main application and login logic
├── sample_sales.csv         # Dummy data for testing
├── .gitignore               # Git ignore rules
└── README.md                # Project documentation
```

# Local Setup Instructions

pip install streamlit pandas mysql-connector-python plotly

# Database Setup

CREATE DATABASE data_detective_db;
USE data_detective_db;

CREATE TABLE store_sales (
id INT AUTO_INCREMENT PRIMARY KEY,
sale_date DATE,
category VARCHAR(100),
revenue DECIMAL(10, 2)
);

# Configure Secrets.toml

[secrets]

# .streamlit/secrets.toml

DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "your_mysql_password"
DB_NAME = "data_detective_db"

# App Login Credentials

APP_USERNAME = "admin"
APP_PASSWORD = "supersecretpassword123"

# Run the Application

streamlit run Dashboard.py
