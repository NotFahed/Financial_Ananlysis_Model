import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import os
from datetime import datetime, date

# --- 1. Page & UI Configuration ---
# Changed the name to Fahad Shahbaz Project
st.set_page_config(page_title="Fahad Shahbaz Project", page_icon="💳", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
    <style>
    header {visibility: hidden;}
    footer {visibility: hidden;}
    div[data-testid="metric-container"] {
        background-color: #f8f9fa;
        border: 1px solid #e0e0e0;
        padding: 5% 10% 5% 10%;
        border-radius: 10px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.05);
    }
    @media (prefers-color-scheme: dark) {
        div[data-testid="metric-container"] {
            background-color: #1e1e1e;
            border: 1px solid #333;
        }
    }
    </style>
""", unsafe_allow_html=True)

# --- 2. Authentication System ---
def check_login():
    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if not st.session_state.authenticated:
        st.title("🔒 Fahad Shahbaz Project")
        st.markdown("Please log in to access the financial dashboard.")
        
        # Center the login box
        _, col, _ = st.columns([1, 1.5, 1])
        with col:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Login", use_container_width=True)
                
                if submit:
                    # CHANGE YOUR PASSWORD HERE
                    if username == "Fahad" and password == "13fahaad":
                        st.session_state.authenticated = True
                        st.rerun() # Refresh the page to load the dashboard
                    else:
                        st.error("Incorrect username or password.")
        
        # Stop the rest of the script from running if not logged in
        st.stop() 

# Call the login function before loading any database or UI
check_login()


# --- 3. SQLite Database Management ---
DB_FILE = "expenses.db"
CATEGORIES = ["Food & Dining", "Transport", "Utilities", "Entertainment", "Shopping", "Health", "Other"]

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Date TEXT NOT NULL,
            Category TEXT NOT NULL,
            Amount REAL NOT NULL,
            Description TEXT
        )
    ''')
    conn.commit()
    conn.close()

@st.cache_data(ttl=0) 
def load_data():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT * FROM expenses", conn)
    conn.close()
    
    if not df.empty:
        df['Date'] = pd.to_datetime(df['Date']).dt.date
    else:
        df = pd.DataFrame(columns=["id", "Date", "Category", "Amount", "Description"])
    return df

def save_data(date_val, category, amount, description):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        INSERT INTO expenses (Date, Category, Amount, Description) 
        VALUES (?, ?, ?, ?)
    ''', (str(date_val), category, amount, description))
    conn.commit()
    conn.close()

def update_data(record_id, date_val, category, amount, description):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        UPDATE expenses 
        SET Date = ?, Category = ?, Amount = ?, Description = ?
        WHERE id = ?
    ''', (str(date_val), category, amount, description, record_id))
    conn.commit()
    conn.close()

def delete_data(record_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('DELETE FROM expenses WHERE id = ?', (record_id,))
    conn.commit()
    conn.close()

@st.cache_data
def convert_df_to_csv(df):
    return df.to_csv(index=False).encode('utf-8')

init_db()
df = load_data()

# --- 4. Sidebar Navigation & Settings ---
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/5501/5501375.png", width=60)
st.sidebar.title("Fahad Shahbaz Project")
st.sidebar.markdown("---")
page = st.sidebar.radio("Navigation", ["📊 Dashboard", "➕ Log Expense", "📜 Transaction History"])
st.sidebar.markdown("---")

st.sidebar.subheader("🎯 Monthly Budget")
budget_limit = st.sidebar.number_input("Set Budget (Rs.)", min_value=1000.0, value=25000.0, step=1000.0)

this_month = date.today().replace(day=1)
monthly_spend = df[df['Date'] >= this_month]['Amount'].sum() if not df.empty else 0
st.sidebar.metric("Total Spent This Month", f"Rs. {monthly_spend:,.2f}")

# Logout Button
if st.sidebar.button("Log Out"):
    st.session_state.authenticated = False
    st.rerun()

# --- 5. Page Routing ---

if page == "📊 Dashboard":
    st.title("Financial Dashboard")
    st.markdown("Visual overview of your daily and monthly spending.")
    
    budget_percentage = min(monthly_spend / budget_limit, 1.0)
    st.progress(budget_percentage)
    
    if monthly_spend > budget_limit:
        st.error(f"⚠️ You have exceeded your monthly budget by Rs. {monthly_spend - budget_limit:,.2f}!")
    else:
        st.success(f"✅ Rs. {budget_limit - monthly_spend:,.2f} remaining in your budget for this month.")
        
    st.markdown("---")
    
    if df.empty:
        st.info("No data available yet. Go to 'Log Expense' to add your first transaction.")
    else:
        today = date.today()
        daily_df = df[df['Date'] == today]
        monthly_df = df[(df['Date'] >= today.replace(day=1))]
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(label="Today's Spend", value=f"Rs. {daily_df['Amount'].sum():,.2f}")
        with col2:
            st.metric(label="Month to Date", value=f"Rs. {monthly_df['Amount'].sum():,.2f}")
        with col3:
            avg_daily = monthly_df['Amount'].sum() / today.day
            st.metric(label="Avg Daily Spend", value=f"Rs. {avg_daily:,.2f}")
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        chart_col1, chart_col2 = st.columns([1, 1.5])
        
        with chart_col1:
            st.subheader("Today's Breakdown")
            if daily_df.empty:
                st.write("No spending today! 🎉")
            else:
                fig_pie = px.pie(daily_df, values='Amount', names='Category', hole=0.5,
                                 color_discrete_sequence=px.colors.qualitative.Pastel)
                fig_pie.update_layout(margin=dict(t=0, b=0, l=0, r=0), showlegend=False)
                fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig_pie, use_container_width=True)
                
        with chart_col2:
            st.subheader("Monthly Trend")
            if monthly_df.empty:
                st.write("No spending this month yet.")
            else:
                trend_df = monthly_df.groupby('Date')['Amount'].sum().reset_index()
                fig_bar = px.bar(trend_df, x='Date', y='Amount', 
                                 color_discrete_sequence=['#4C72B0'])
                fig_bar.update_layout(margin=dict(t=0, b=0, l=0, r=0), 
                                      xaxis_title="", yaxis_title="Amount (Rs.)",
                                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                fig_bar.update_yaxes(showgrid=True, gridwidth=1, gridcolor='LightGray')
                st.plotly_chart(fig_bar, use_container_width=True)

elif page == "➕ Log Expense":
    st.title("Log a New Expense")
    st.markdown("Enter the details of your transaction below.")
    
    _, col, _ = st.columns([1, 2, 1])
    with col:
        with st.form("expense_form", clear_on_submit=True):
            exp_date = st.date_input("Transaction Date", date.today())
            category = st.selectbox("Category", CATEGORIES)
            amount = st.number_input("Amount (Rs.)", min_value=0.0, format="%.2f", step=100.0)
            description = st.text_input("Description (Optional)")
            
            submitted = st.form_submit_button("💳 Save Transaction", use_container_width=True)
            
            if submitted:
                if amount > 0:
                    save_data(exp_date, category, amount, description)
                    st.success(f"Success! Rs. {amount:,.2f} added to {category}.")
                else:
                    st.error("Amount must be greater than 0.")

elif page == "📜 Transaction History":
    st.title("Transaction History")
    st.markdown("Search, filter, edit, or delete your past expenses.")
    
    if df.empty:
        st.info("No transactions found.")
    else:
        csv_data = convert_df_to_csv(df)
        st.download_button(
            label="📥 Download All Data as CSV",
            data=csv_data,
            file_name=f'fintrack_export_{date.today()}.csv',
            mime='text/csv',
        )
        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            search_term = st.text_input("🔍 Search Description", "")
        with col2:
            cat_filter = st.multiselect("📂 Filter by Category", CATEGORIES, default=CATEGORIES)
            
        filtered_df = df.copy()
        if search_term:
            filtered_df = filtered_df[filtered_df['Description'].str.contains(search_term, case=False, na=False)]
        if cat_filter:
            filtered_df = filtered_df[filtered_df['Category'].isin(cat_filter)]
            
        st.dataframe(
            filtered_df[['id', 'Date', 'Category', 'Amount', 'Description']].sort_values(by="Date", ascending=False).style.format({'Amount': '{:,.2f}'}),
            use_container_width=True,
            hide_index=True
        )
        
        st.divider()
        st.subheader("⚙️ Manage Transactions")
        
        if not filtered_df.empty:
            def format_dropdown(record_id):
                row = filtered_df[filtered_df['id'] == record_id].iloc[0]
                return f"ID {record_id}: {row['Date']} - {row['Category']} (Rs. {row['Amount']})"
                
            selected_id = st.selectbox(
                "Select a transaction to modify:", 
                options=filtered_df['id'].tolist(), 
                format_func=format_dropdown
            )
            
            if selected_id:
                current_row = filtered_df[filtered_df['id'] == selected_id].iloc[0]
                
                with st.form("edit_delete_form"):
                    st.markdown("**Edit Details:**")
                    
                    new_date = st.date_input("Date", current_row['Date'])
                    cat_index = CATEGORIES.index(current_row['Category']) if current_row['Category'] in CATEGORIES else 0
                    new_cat = st.selectbox("Category", CATEGORIES, index=cat_index)
                    new_amt = st.number_input("Amount (Rs.)", min_value=0.0, value=float(current_row['Amount']), step=100.0)
                    
                    desc_val = current_row['Description']
                    new_desc = st.text_input("Description", value=desc_val if pd.notna(desc_val) else "")
                    
                    btn_col1, btn_col2 = st.columns(2)
                    update_submit = btn_col1.form_submit_button("💾 Update", use_container_width=True)
                    delete_submit = btn_col2.form_submit_button("🗑️ Delete", use_container_width=True)
                    
                    if update_submit:
                        update_data(selected_id, new_date, new_cat, new_amt, new_desc)
                        st.success("Updated successfully!")
                        st.rerun()
                        
                    if delete_submit:
                        delete_data(selected_id)
                        st.success("Deleted successfully!")
                        st.rerun()