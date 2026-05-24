import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import hashlib
from datetime import datetime, date

# --- 1. Page & UI Configuration ---
st.set_page_config(page_title="Fahad Shahbaz Project", page_icon="💳", layout="wide", initial_sidebar_state="expanded")

# FUTURISTIC CSS INJECTION WITH ANIMATED BACKGROUND
st.markdown("""
    <style>
    header {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* 1. Animated Gradient Background */
    .stApp {
        background: linear-gradient(-45deg, #050914, #0a1128, #051923, #001219);
        background-size: 400% 400%;
        animation: gradientBG 15s ease infinite;
        color: #e0e6ed;
        position: relative;
        overflow: hidden;
    }
    
    @keyframes gradientBG {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* 2. Floating Glowing Orbs (Mesh Effect) */
    .stApp::before {
        content: '';
        position: fixed;
        top: -10%; left: -10%;
        width: 500px; height: 500px;
        background: radial-gradient(circle, #00FFAA 0%, transparent 70%);
        filter: blur(120px);
        opacity: 0.15;
        animation: floatOrb 12s ease-in-out infinite alternate;
        pointer-events: none;
        z-index: 0;
    }
    
    .stApp::after {
        content: '';
        position: fixed;
        bottom: -10%; right: -10%;
        width: 600px; height: 600px;
        background: radial-gradient(circle, #7000FF 0%, transparent 70%);
        filter: blur(150px);
        opacity: 0.15;
        animation: floatOrb2 15s ease-in-out infinite alternate;
        pointer-events: none;
        z-index: 0;
    }

    @keyframes floatOrb {
        0% { transform: translate(0px, 0px) scale(1); }
        100% { transform: translate(100px, 100px) scale(1.2); }
    }
    @keyframes floatOrb2 {
        0% { transform: translate(0px, 0px) scale(1); }
        100% { transform: translate(-100px, -150px) scale(1.1); }
    }

    /* Keep UI elements above the background */
    .block-container {
        position: relative;
        z-index: 1;
    }

    /* Sidebar Restyling */
    [data-testid="stSidebar"] {
        background-color: rgba(10, 15, 28, 0.75) !important;
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border-right: 1px solid rgba(0, 255, 170, 0.2);
    }

    /* Enhanced Glassmorphism Cards */
    div[data-testid="metric-container"], .stForm {
        background: rgba(16, 24, 39, 0.4) !important;
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        padding: 5% 10%;
        border-radius: 16px !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3) !important;
        transition: transform 0.3s ease, border 0.3s ease;
    }
    
    div[data-testid="metric-container"]:hover {
        transform: translateY(-5px);
        border: 1px solid rgba(0, 255, 170, 0.4) !important;
    }

    /* Glowing Metric Values */
    div[data-testid="metric-container"] > div > div {
        color: #00FFAA !important;
        text-shadow: 0 0 15px rgba(0, 255, 170, 0.4);
        font-family: 'Courier New', Courier, monospace;
    }

    /* Cyberpunk Buttons */
    div.stButton > button {
        background: linear-gradient(90deg, rgba(0,255,170,0.1) 0%, rgba(0,255,170,0.05) 100%);
        color: #00FFAA;
        border: 1px solid rgba(0, 255, 170, 0.5);
        border-radius: 8px;
        transition: all 0.3s ease;
        text-transform: uppercase;
        font-weight: bold;
        letter-spacing: 1px;
    }
    div.stButton > button:hover {
        background: #00FFAA;
        box-shadow: 0 0 20px rgba(0,255,170,0.6);
        color: #050914 !important;
        border: 1px solid #00FFAA;
        transform: scale(1.02);
    }

    /* Input Fields Styling */
    .stTextInput input, .stNumberInput input, .stSelectbox > div > div {
        background-color: rgba(0, 0, 0, 0.3) !important;
        color: #00FFAA !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 8px;
    }
    .stTextInput input:focus, .stNumberInput input:focus {
        border: 1px solid #00FFAA !important;
        box-shadow: 0 0 15px rgba(0, 255, 170, 0.2) !important;
    }

    /* Modern Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #050914;
    }
    ::-webkit-scrollbar-thumb {
        background: rgba(0, 255, 170, 0.3);
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(0, 255, 170, 0.8);
    }
    </style>
""", unsafe_allow_html=True)

DB_FILE = "expenses.db"
CATEGORIES = ["Food & Dining", "Transport", "Utilities", "Entertainment", "Shopping", "Health", "Other"]

# --- 2. Security & Database Initialization ---
def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Create Users Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    # Create Expenses Table (Now linked to user_id)
    c.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            Date TEXT NOT NULL,
            Category TEXT NOT NULL,
            Amount REAL NOT NULL,
            Description TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- 3. Database CRUD Operations (User-Specific) ---
def add_user(username, password):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hash_password(password)))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False # Username already exists
    finally:
        conn.close()

def login_user(username, password):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('SELECT id, password FROM users WHERE username = ?', (username,))
    data = c.fetchone()
    conn.close()
    if data and data[1] == hash_password(password):
        return data[0] # Return user_id
    return None

def load_data(user_id):
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT * FROM expenses WHERE user_id = ?", conn, params=(user_id,))
    conn.close()
    if not df.empty:
        df['Date'] = pd.to_datetime(df['Date']).dt.date
    else:
        df = pd.DataFrame(columns=["id", "user_id", "Date", "Category", "Amount", "Description"])
    return df

def save_data(user_id, date_val, category, amount, description):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        INSERT INTO expenses (user_id, Date, Category, Amount, Description) 
        VALUES (?, ?, ?, ?, ?)
    ''', (user_id, str(date_val), category, amount, description))
    conn.commit()
    conn.close()

def update_data(record_id, user_id, date_val, category, amount, description):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        UPDATE expenses 
        SET Date = ?, Category = ?, Amount = ?, Description = ?
        WHERE id = ? AND user_id = ?
    ''', (str(date_val), category, amount, description, record_id, user_id))
    conn.commit()
    conn.close()

def delete_data(record_id, user_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('DELETE FROM expenses WHERE id = ? AND user_id = ?', (record_id, user_id))
    conn.commit()
    conn.close()

@st.cache_data
def convert_df_to_csv(df):
    return df.to_csv(index=False).encode('utf-8')

# --- 4. Multi-Tenant Authentication System ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.username = None

if not st.session_state.authenticated:
    st.title("🔒 SECURE ACCESS TERMINAL")
    st.markdown("Authenticate to access your isolated financial mainframe.")
    
    _, col, _ = st.columns([1, 1.5, 1])
    with col:
        tab1, tab2 = st.tabs(["Login", "Create Account"])
        
        with tab1:
            with st.form("login_form"):
                log_user = st.text_input("Username")
                log_pass = st.text_input("Password", type="password")
                submit_login = st.form_submit_button("Initialize Override", use_container_width=True)
                
                if submit_login:
                    user_id = login_user(log_user, log_pass)
                    if user_id:
                        st.session_state.authenticated = True
                        st.session_state.user_id = user_id
                        st.session_state.username = log_user
                        st.rerun()
                    else:
                        st.error("ACCESS DENIED: Incorrect credentials.")
                        
        with tab2:
            with st.form("register_form"):
                reg_user = st.text_input("Choose Username")
                reg_pass = st.text_input("Choose Password", type="password")
                submit_reg = st.form_submit_button("Register Account", use_container_width=True)
                
                if submit_reg:
                    if len(reg_user) < 3 or len(reg_pass) < 5:
                        st.warning("Username must be 3+ chars and password 5+ chars.")
                    elif add_user(reg_user, reg_pass):
                        st.success("Account created! You may now log in via the Login tab.")
                    else:
                        st.error("Username already exists. Please choose another.")
    st.stop()

# --- 5. Main App Logic (Only runs if authenticated) ---
df = load_data(st.session_state.user_id)

st.sidebar.image("https://cdn-icons-png.flaticon.com/512/5501/5501375.png", width=60)
st.sidebar.title(f"{st.session_state.username}'s Dashboard")
st.sidebar.markdown("---")
page = st.sidebar.radio("Navigation Menu", ["📊 Dashboard Core", "➕ Log Transaction", "📜 Data Ledger"])
st.sidebar.markdown("---")

st.sidebar.subheader("🎯 Monthly Budget Parameter")
# Storing budget in session state so it persists during navigation
if "budget_limit" not in st.session_state:
    st.session_state.budget_limit = 25000.0

budget_limit = st.sidebar.number_input("Set Budget (Rs.)", min_value=1000.0, value=st.session_state.budget_limit, step=1000.0)
st.session_state.budget_limit = budget_limit

this_month = date.today().replace(day=1)
monthly_spend = df[df['Date'] >= this_month]['Amount'].sum() if not df.empty else 0
st.sidebar.metric("Total Spent This Month", f"Rs. {monthly_spend:,.2f}")

if st.sidebar.button("Log Out"):
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.username = None
    st.rerun()

# --- Page Routing ---
if page == "📊 Dashboard Core":
    st.title("Financial Telemetry")
    st.markdown(f"Welcome back, **{st.session_state.username}**. Here is your real-time capital allocation.")
    
    budget_percentage = min(monthly_spend / budget_limit, 1.0)
    st.progress(budget_percentage)
    
    if monthly_spend > budget_limit:
        st.error(f"⚠️ SYSTEM WARNING: Budget limit exceeded by Rs. {monthly_spend - budget_limit:,.2f}!")
    else:
        st.success(f"✅ SYSTEM OPTIMAL: Rs. {budget_limit - monthly_spend:,.2f} remaining bandwidth.")
        
    st.markdown("---")
    
    if df.empty:
        st.info("No telemetry data available. Navigate to 'Log Transaction' to initialize.")
    else:
        today = date.today()
        daily_df = df[df['Date'] == today]
        monthly_df = df[(df['Date'] >= today.replace(day=1))]
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(label="Today's Outflow", value=f"Rs. {daily_df['Amount'].sum():,.2f}")
        with col2:
            st.metric(label="Month to Date", value=f"Rs. {monthly_df['Amount'].sum():,.2f}")
        with col3:
            avg_daily = monthly_df['Amount'].sum() / today.day
            st.metric(label="Avg Daily Burn Rate", value=f"Rs. {avg_daily:,.2f}")
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        chart_col1, chart_col2 = st.columns([1, 1.5])
        neon_colors = ['#00FFAA', '#00B8FF', '#7000FF', '#FF0055', '#FFD700', '#00FF55', '#FF5500']
        
        with chart_col1:
            st.subheader("Daily Distribution")
            if daily_df.empty:
                st.write("No outflow detected today.")
            else:
                fig_pie = px.pie(daily_df, values='Amount', names='Category', hole=0.6,
                                 color_discrete_sequence=neon_colors, template="plotly_dark")
                fig_pie.update_layout(margin=dict(t=0, b=0, l=0, r=0), showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                fig_pie.update_traces(textposition='inside', textinfo='percent+label', marker=dict(line=dict(color='#000000', width=2)))
                st.plotly_chart(fig_pie, use_container_width=True)
                
        with chart_col2:
            st.subheader("Monthly Trajectory")
            if monthly_df.empty:
                st.write("No telemetry recorded this month.")
            else:
                trend_df = monthly_df.groupby('Date')['Amount'].sum().reset_index()
                fig_bar = px.bar(trend_df, x='Date', y='Amount', color_discrete_sequence=['#00FFAA'], template="plotly_dark")
                fig_bar.update_layout(margin=dict(t=0, b=0, l=0, r=0), xaxis_title="", yaxis_title="Volume (Rs.)", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                fig_bar.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0, 255, 170, 0.1)')
                st.plotly_chart(fig_bar, use_container_width=True)

elif page == "➕ Log Transaction":
    st.title("Input New Data")
    
    _, col, _ = st.columns([1, 2, 1])
    with col:
        with st.form("expense_form", clear_on_submit=True):
            exp_date = st.date_input("Transaction Date", date.today())
            category = st.selectbox("Category Node", CATEGORIES)
            amount = st.number_input("Amount (Rs.)", min_value=0.0, format="%.2f", step=100.0)
            description = st.text_input("Description Log (Optional)")
            submitted = st.form_submit_button("💳 COMMIT TRANSACTION", use_container_width=True)
            
            if submitted:
                if amount > 0:
                    save_data(st.session_state.user_id, exp_date, category, amount, description)
                    st.success(f"Sync complete! Rs. {amount:,.2f} registered.")
                else:
                    st.error("Invalid syntax: Amount must be greater than 0.")

elif page == "📜 Data Ledger":
    st.title("System Ledger")
    
    if df.empty:
        st.info("Ledger is currently empty.")
    else:
        csv_data = convert_df_to_csv(df)
        st.download_button(label="📥 EXPORT LEDGER (CSV)", data=csv_data, file_name=f'{st.session_state.username}_export_{date.today()}.csv', mime='text/csv')
        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            search_term = st.text_input("🔍 Query Description", "")
        with col2:
            cat_filter = st.multiselect("📂 Filter Nodes", CATEGORIES, default=CATEGORIES)
            
        filtered_df = df.copy()
        if search_term:
            filtered_df = filtered_df[filtered_df['Description'].str.contains(search_term, case=False, na=False)]
        if cat_filter:
            filtered_df = filtered_df[filtered_df['Category'].isin(cat_filter)]
            
        st.dataframe(filtered_df[['id', 'Date', 'Category', 'Amount', 'Description']].sort_values(by="Date", ascending=False).style.format({'Amount': '{:,.2f}'}), use_container_width=True, hide_index=True)
        
        st.divider()
        st.subheader("⚙️ Database Mutator")
        
        if not filtered_df.empty:
            def format_dropdown(record_id):
                row = filtered_df[filtered_df['id'] == record_id].iloc[0]
                return f"ID {record_id}: {row['Date']} - {row['Category']} (Rs. {row['Amount']})"
                
            selected_id = st.selectbox("Select a node to override:", options=filtered_df['id'].tolist(), format_func=format_dropdown)
            
            if selected_id:
                current_row = filtered_df[filtered_df['id'] == selected_id].iloc[0]
                
                with st.form("edit_delete_form"):
                    new_date = st.date_input("Date", current_row['Date'])
                    cat_index = CATEGORIES.index(current_row['Category']) if current_row['Category'] in CATEGORIES else 0
                    new_cat = st.selectbox("Category", CATEGORIES, index=cat_index)
                    new_amt = st.number_input("Amount (Rs.)", min_value=0.0, value=float(current_row['Amount']), step=100.0)
                    desc_val = current_row['Description']
                    new_desc = st.text_input("Description", value=desc_val if pd.notna(desc_val) else "")
                    
                    btn_col1, btn_col2 = st.columns(2)
                    update_submit = btn_col1.form_submit_button("💾 OVERWRITE", use_container_width=True)
                    delete_submit = btn_col2.form_submit_button("🗑️ PURGE", use_container_width=True)
                    
                    if update_submit:
                        update_data(selected_id, st.session_state.user_id, new_date, new_cat, new_amt, new_desc)
                        st.success("Override successful.")
                        st.rerun()
                        
                    if delete_submit:
                        delete_data(selected_id, st.session_state.user_id)
                        st.success("Data purged from system.")
                        st.rerun()
