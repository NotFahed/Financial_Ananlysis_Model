import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import hashlib
from datetime import datetime, date

# --- 1. Page Configuration (Updated to ClearSpend AI) ---
st.set_page_config(
    page_title="ClearSpend AI", 
    page_icon="ClearSpend Logo.png", 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# --- 2. Advanced Sky Blue & Eye-Catching CSS ---
st.markdown("""
    <style>
    /* Hide footer and adjust header */
    [data-testid="stHeader"] {background: transparent !important;}
    footer {visibility: hidden;}
    
    /* Beautiful Sky Blue Animated Gradient Background */
    .stApp {
        background: linear-gradient(135deg, #e0f2fe 0%, #bae6fd 50%, #7dd3fc 100%);
        background-size: 200% 200%;
        animation: skyBG 15s ease infinite;
        background-attachment: fixed;
    }
    
    /* EYE CATCHING ELEMENTS: Animated Floating Glass Orbs */
    .stApp::before, .stApp::after {
        content: '';
        position: fixed;
        border-radius: 50%;
        filter: blur(60px);
        z-index: 0;
        animation: floatOrb 20s infinite ease-in-out alternate;
    }
    .stApp::before {
        width: 400px; height: 400px;
        background: rgba(2, 132, 199, 0.2);
        top: -10%; left: 5%;
    }
    .stApp::after {
        width: 500px; height: 500px;
        background: rgba(14, 165, 233, 0.15);
        bottom: -10%; right: 5%;
        animation-delay: -10s;
    }
    
    @keyframes skyBG {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes floatOrb {
        0% { transform: translate(0, 0) scale(1); }
        100% { transform: translate(50px, -50px) scale(1.1); }
    }

    /* Keep UI elements above background */
    .stMainBlockContainer, .block-container {
        position: relative !important;
        z-index: 10 !important;
        padding-top: 1rem !important;
        background: transparent !important;
    }

    /* Standard Dark Text for overall app */
    h1, h2, h3, p, span, label, div[data-testid="stMarkdownContainer"] > p {
        color: #0f172a; 
    }

    /* ==========================================================
       BULLETPROOF BALANCE CARD CSS (Forces White Text)
       ========================================================== */
    .safe-balance-card {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%) !important;
        padding: 35px !important;
        border-radius: 20px !important;
        text-align: center !important;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        margin-bottom: 25px !important;
    }
    .safe-balance-card h3 {
        color: #38bdf8 !important; /* Bright Cyan */
        margin-bottom: 5px !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        font-size: 1.1rem !important;
        letter-spacing: 1px !important;
    }
    .safe-balance-card h1 {
        color: #ffffff !important; /* Pure White */
        font-size: 4rem !important;
        margin: 0 !important;
        font-weight: 900 !important;
        text-shadow: 0 2px 10px rgba(0,0,0,0.3) !important;
    }

    /* Danger Card (Overbudget) */
    .danger-balance-card {
        background: linear-gradient(135deg, #7f1d1d 0%, #dc2626 100%) !important;
        padding: 35px !important;
        border-radius: 20px !important;
        text-align: center !important;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        margin-bottom: 25px !important;
    }
    .danger-balance-card h3 {
        color: #fca5a5 !important; /* Light Red/Pink */
        margin-bottom: 5px !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        font-size: 1.1rem !important;
        letter-spacing: 1px !important;
    }
    .danger-balance-card h1 {
        color: #ffffff !important; /* Pure White */
        font-size: 4rem !important;
        margin: 0 !important;
        font-weight: 900 !important;
        text-shadow: 0 2px 10px rgba(0,0,0,0.3) !important;
    }
    /* ========================================================== */

    /* THE LOGIN BOX & REGULAR CARDS: White Glass look */
    .stForm, .card-container {
        background: rgba(255, 255, 255, 0.85) !important; 
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255,255,255, 0.8) !important;
        border-radius: 16px !important;
        padding: 30px !important;
        box-shadow: 0 15px 35px rgba(2, 132, 199, 0.15) !important;
    }

    /* Clean Metric Cards for Dashboard */
    div[data-testid="metric-container"] {
        background: rgba(255, 255, 255, 0.95) !important;
        border: 1px solid #bae6fd !important;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(2, 132, 199, 0.08);
    }
    div[data-testid="metric-container"] label {
        color: #475569 !important; 
        font-weight: 600;
    }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color: #0284c7 !important; 
        font-weight: 800;
    }

    /* Modern Blue Gradient Buttons */
    div.stButton > button {
        background: linear-gradient(90deg, #0284c7 0%, #0ea5e9 100%); 
        border: none;
        color: #ffffff !important;
        border-radius: 8px;
        font-weight: 600;
        padding: 12px 20px;
        box-shadow: 0 4px 15px rgba(2, 132, 199, 0.4);
        transition: all 0.3s ease;
    }
    div.stButton > button * {
        color: #ffffff !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(2, 132, 199, 0.5);
    }

    /* Input Fields */
    .stTextInput input, .stNumberInput input, .stSelectbox > div > div {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1px solid #7dd3fc !important;
        border-radius: 8px;
    }
    
    /* Sidebar Layout */
    [data-testid="stSidebar"] {
        background-color: rgba(255, 255, 255, 0.7) !important;
        backdrop-filter: blur(15px);
        border-right: 1px solid #bae6fd;
    }
    </style>
""", unsafe_allow_html=True)

DB_FILE = "expenses.db"
CATEGORIES = ["Food & Dining", "Transport", "Utilities", "Entertainment", "Shopping", "Health", "Other"]

# --- 3. Database Functions ---
def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    Date TEXT NOT NULL,
                    Category TEXT NOT NULL,
                    Amount REAL NOT NULL,
                    Description TEXT,
                    FOREIGN KEY (user_id) REFERENCES users (id))''')
    conn.commit()
    conn.close()

init_db()

def add_user(username, password):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hash_password(password)))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def login_user(username, password):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('SELECT id, password FROM users WHERE username = ?', (username,))
    data = c.fetchone()
    conn.close()
    if data and data[1] == hash_password(password):
        return data[0]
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
    c.execute('INSERT INTO expenses (user_id, Date, Category, Amount, Description) VALUES (?, ?, ?, ?, ?)', 
              (user_id, str(date_val), category, amount, description))
    conn.commit()
    conn.close()

def update_data(record_id, user_id, date_val, category, amount, description):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('UPDATE expenses SET Date = ?, Category = ?, Amount = ?, Description = ? WHERE id = ? AND user_id = ?', 
              (str(date_val), category, amount, description, record_id, user_id))
    conn.commit()
    conn.close()

def delete_data(record_id, user_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('DELETE FROM expenses WHERE id = ? AND user_id = ?', (record_id, user_id))
    conn.commit()
    conn.close()

# --- 4. Login System ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.username = None

if not st.session_state.authenticated:
    
    col_left, col_space, col_right = st.columns([1.2, 0.1, 1.2])
    
    with col_left:
        st.image("ClearSpend Logo.png", width=350)
        st.markdown("<h1 style='font-size: 3rem; margin-bottom: 0; color: #0f172a;'>Financial Clarity.</h1>", unsafe_allow_html=True)
        st.markdown("<h3 style='color: #0284c7; margin-top: 0;'>Simplified.</h3>", unsafe_allow_html=True)
        st.markdown("<p style='font-size: 1.1rem; color: #334155;'>ClearSpend AI helps you track your daily expenditures, analyze your spending volatility, and manage your budget with absolute precision.</p>", unsafe_allow_html=True)
        
    with col_right:
        with st.container():
            st.markdown("<h3 style='text-align: center; color: #0f172a;'>Portal Access</h3>", unsafe_allow_html=True)
            tab1, tab2 = st.tabs(["🔑 Log In", "📝 Register"])
            
            with tab1:
                with st.form("login_form"):
                    log_user = st.text_input("Username")
                    log_pass = st.text_input("Password", type="password")
                    st.markdown("<br>", unsafe_allow_html=True)
                    submit_login = st.form_submit_button("SECURE LOGIN", use_container_width=True)
                    
                    if submit_login:
                        user_id = login_user(log_user, log_pass)
                        if user_id:
                            st.session_state.authenticated = True
                            st.session_state.user_id = user_id
                            st.session_state.username = log_user
                            st.rerun()
                        else:
                            st.error("Incorrect username or password.")
                            
            with tab2:
                with st.form("register_form"):
                    reg_user = st.text_input("Choose Username")
                    reg_pass = st.text_input("Choose Password", type="password")
                    st.markdown("<br>", unsafe_allow_html=True)
                    submit_reg = st.form_submit_button("CREATE ACCOUNT", use_container_width=True)
                    
                    if submit_reg:
                        if len(reg_user) < 3 or len(reg_pass) < 5:
                            st.warning("Username must be 3+ chars and password 5+ chars.")
                        elif add_user(reg_user, reg_pass):
                            st.success("Account created successfully! You can now log in.")
                        else:
                            st.error("Username already exists. Try another.")
                            
    # FOOTER
    st.markdown("<br><br><br><br>", unsafe_allow_html=True)
    st.markdown("""
        <div style='text-align: center; width: 100%;'>
            <p style='color: #64748b; font-weight: 600; font-size: 0.95rem; letter-spacing: 0.5px;'>
                &copy; 2026 Fahad Shahbaz Kamyana. All rights reserved.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    st.stop()

# --- 5. Main App UI ---
df = load_data(st.session_state.user_id)

st.sidebar.image("ClearSpend Logo.png", width=180)
st.sidebar.markdown(f"<h3 style='color: #0284c7;'>Hello, {st.session_state.username} 👋</h3>", unsafe_allow_html=True)
st.sidebar.markdown("---")
page = st.sidebar.radio("Navigation Menu", ["📊 Dashboard Area", "➕ Add Transaction", "📜 Master Ledger"])
st.sidebar.markdown("---")

if "budget_limit" not in st.session_state:
    st.session_state.budget_limit = 25000.0

st.sidebar.markdown("**⚙️ Quick Settings**")
budget_limit = st.sidebar.number_input("Monthly Target (Rs.)", min_value=1000.0, value=st.session_state.budget_limit, step=1000.0)
st.session_state.budget_limit = budget_limit
st.sidebar.markdown("<br>", unsafe_allow_html=True)

if st.sidebar.button("🚪 Secure Logout", use_container_width=True):
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.username = None
    st.rerun()

# --- Page Routing ---
if page == "📊 Dashboard Area":
    
    this_month = date.today().replace(day=1)
    monthly_spend = df[df['Date'] >= this_month]['Amount'].sum() if not df.empty else 0
    remaining_balance = budget_limit - monthly_spend
    
    # 1. BULLETPROOF BALANCE CARDS (Using CSS Classes)
    if remaining_balance >= 0:
        st.markdown(f"""
            <div class='safe-balance-card'>
                <h3>Available Balance This Month</h3>
                <h1>Rs. {remaining_balance:,.2f}</h1>
            </div>
        """, unsafe_allow_html=True)
    else:
         st.markdown(f"""
            <div class='danger-balance-card'>
                <h3>Overbudget Warning!</h3>
                <h1>Rs. {abs(remaining_balance):,.2f} (Over)</h1>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<h3 style='color: #0f172a;'>📈 Quick Statistics</h3>", unsafe_allow_html=True)
    
    if df.empty:
        st.info("No data yet. Head to 'Add Transaction' to get started.")
    else:
        today = date.today()
        daily_df = df[df['Date'] == today]
        monthly_df = df[(df['Date'] >= today.replace(day=1))]
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Spent Today", f"Rs. {daily_df['Amount'].sum():,.2f}")
        with col2:
            st.metric("Total Spent This Month", f"Rs. {monthly_df['Amount'].sum():,.2f}")
        with col3:
            avg_daily = monthly_df['Amount'].sum() / today.day
            st.metric("Avg. Daily Spend", f"Rs. {avg_daily:,.2f}")
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        st.markdown("<h3 style='color: #0f172a;'>📉 Financial Breakdown</h3>", unsafe_allow_html=True)
        chart_col1, chart_col2 = st.columns([1.2, 1])
        
        with chart_col1:
            if monthly_df.empty:
                st.write("No categories to display.")
            else:
                fig_pie = px.pie(monthly_df, values='Amount', names='Category', hole=0.65, template="plotly_white", 
                                 title="Expenditure by Category",
                                 color_discrete_sequence=["#0284c7", "#0ea5e9", "#38bdf8", "#7dd3fc"])
                fig_pie.update_layout(margin=dict(t=40, b=10, l=10, r=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig_pie, use_container_width=True)
                
        with chart_col2:
            st.markdown("**Recent Transactions**")
            if not df.empty:
                recent_df = df.sort_values(by="Date", ascending=False).head(5)
                st.dataframe(recent_df[['Date', 'Category', 'Amount']], use_container_width=True, hide_index=True)
            else:
                st.write("No recent transactions.")
            
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("**Budget Usage**")
            budget_percentage = min(monthly_spend / budget_limit, 1.0)
            st.progress(budget_percentage)
            st.write(f"Used {budget_percentage*100:.1f}% of Rs. {budget_limit:,.2f}")

elif page == "➕ Add Transaction":
    st.markdown("<h1 style='color: #0f172a;'>Log New Expenditure</h1>", unsafe_allow_html=True)
    
    _, col, _ = st.columns([1, 2, 1])
    with col:
        with st.form("expense_form", clear_on_submit=True):
            exp_date = st.date_input("Date", date.today())
            category = st.selectbox("Category", CATEGORIES)
            amount = st.number_input("Amount (Rs.)", min_value=0.0, format="%.2f", step=100.0)
            description = st.text_input("Note (Optional)", placeholder="e.g. Lunch at university...")
            st.markdown("<br>", unsafe_allow_html=True)
            submitted = st.form_submit_button("SAVE TRANSACTION", use_container_width=True)
            
            if submitted:
                if amount > 0:
                    save_data(st.session_state.user_id, exp_date, category, amount, description)
                    st.success(f"Successfully recorded Rs. {amount:,.2f} for {category}.")
                else:
                    st.error("Amount must be greater than zero.")

elif page == "📜 Master Ledger":
    st.markdown("<h1 style='color: #0f172a;'>Complete Financial Ledger</h1>", unsafe_allow_html=True)
    
    if df.empty:
        st.info("Your ledger is empty.")
    else:
        st.download_button("📥 Export Data (CSV)", data=df.to_csv(index=False).encode('utf-8'), 
                           file_name=f'{st.session_state.username}_expenses.csv', mime='text/csv')
        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            search_term = st.text_input("🔍 Search by note...")
        with col2:
            cat_filter = st.multiselect("📂 Filter by categories", CATEGORIES, default=CATEGORIES)
            
        filtered_df = df.copy()
        if search_term:
            filtered_df = filtered_df[filtered_df['Description'].str.contains(search_term, case=False, na=False)]
        if cat_filter:
            filtered_df = filtered_df[filtered_df['Category'].isin(cat_filter)]
            
        st.dataframe(filtered_df[['id', 'Date', 'Category', 'Amount', 'Description']].sort_values(by="Date", ascending=False).style.format({'Amount': '{:,.2f}'}), use_container_width=True, hide_index=True)
        
        st.divider()
        st.markdown("<h3 style='color: #0f172a;'>Edit or Delete Records</h3>", unsafe_allow_html=True)
        
        if not filtered_df.empty:
            selected_id = st.selectbox("Select ID to modify:", options=filtered_df['id'].tolist(), 
                                       format_func=lambda x: f"ID {x}: Rs. {filtered_df[filtered_df['id'] == x].iloc[0]['Amount']}")
            
            if selected_id:
                current_row = filtered_df[filtered_df['id'] == selected_id].iloc[0]
                
                with st.expander("Update Selected Transaction", expanded=True):
                    with st.form("edit_delete_form"):
                        new_date = st.date_input("Date", current_row['Date'])
                        new_cat = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(current_row['Category']) if current_row['Category'] in CATEGORIES else 0)
                        new_amt = st.number_input("Amount (Rs.)", min_value=0.0, value=float(current_row['Amount']), step=100.0)
                        new_desc = st.text_input("Note", value=current_row['Description'] if pd.notna(current_row['Description']) else "")
                        
                        st.markdown("<br>", unsafe_allow_html=True)
                        b1, b2 = st.columns(2)
                        if b1.form_submit_button("💾 Save Changes", use_container_width=True):
                            update_data(selected_id, st.session_state.user_id, new_date, new_cat, new_amt, new_desc)
                            st.success("Updated successfully.")
                            st.rerun()
                            
                        if b2.form_submit_button("🗑️ Delete Record", use_container_width=True):
                            delete_data(selected_id, st.session_state.user_id)
                            st.success("Deleted successfully.")
                            st.rerun()
