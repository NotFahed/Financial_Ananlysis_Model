import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import hashlib
from datetime import datetime, date

# --- 1. Page Configuration ---
st.set_page_config(page_title="Fahad Shahbaz Project", page_icon="💳", layout="wide", initial_sidebar_state="expanded")

# --- 2. Light Theme Animated CSS ---
st.markdown("""
    <style>
    /* Hide footer, but make header transparent so the sidebar button still works */
[data-testid="stHeader"] {background: transparent !important;}
footer {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* 1. Soft Light Animated Gradient Background */
    .stApp {
        background: linear-gradient(-45deg, #f5f7fa, #c3cfe2, #e0c3fc, #8ec5fc);
        background-size: 400% 400%;
        animation: gradientBG 15s ease infinite;
    }
    
    @keyframes gradientBG {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* 2. THE CRITICAL FIX: Keep UI above the animation */
    .stMainBlockContainer, .block-container {
        position: relative !important;
        z-index: 10 !important;
        padding-top: 2rem !important;
        background: transparent !important;
    }

    /* Force Dark Text for Light Theme */
    h1, h2, h3, p, span, label, .stMarkdown {
        color: #1e293b !important;
    }

    /* 3. Modern Glassmorphism Forms (Login Box) */
    .stForm {
        background: rgba(255, 255, 255, 0.6) !important;
        backdrop-filter: blur(20px) saturate(160%);
        -webkit-backdrop-filter: blur(20px) saturate(160%);
        border: 1px solid rgba(255, 255, 255, 0.8) !important;
        border-radius: 24px !important;
        padding: 30px !important;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.08) !important;
    }

    /* Clean rounded metric cards */
    div[data-testid="metric-container"] {
        background: rgba(255, 255, 255, 0.7) !important;
        backdrop-filter: blur(15px);
        -webkit-backdrop-filter: blur(15px);
        border: 1px solid rgba(255, 255, 255, 0.9) !important;
        padding: 20px;
        border-radius: 16px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.05);
    }
    
    /* Make metric text pop */
    div[data-testid="metric-container"] label {
        color: #64748b !important;
        font-weight: 600;
    }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color: #4f46e5 !important; /* Indigo accent */
        font-weight: 800;
    }

    /* Modern Gradient Buttons */
    div.stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        color: #ffffff !important;
        border-radius: 12px;
        font-weight: 600;
        letter-spacing: 0.5px;
        padding: 10px 20px;
        box-shadow: 0 4px 15px rgba(118, 75, 162, 0.3);
        transition: all 0.3s ease-in-out;
    }
    div.stButton > button * {
        color: #ffffff !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(118, 75, 162, 0.5);
    }

    /* Input Fields Styling */
    .stTextInput input, .stNumberInput input, .stSelectbox > div > div {
        background-color: rgba(255, 255, 255, 0.9) !important;
        color: #1e293b !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 10px;
        box-shadow: inset 0 2px 4px rgba(0,0,0,0.02);
    }
    .stTextInput input:focus, .stNumberInput input:focus {
        border: 1px solid #667eea !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.2) !important;
    }
    
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: rgba(248, 250, 252, 0.9) !important;
        backdrop-filter: blur(20px);
        border-right: 1px solid #e2e8f0;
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
    # Centered login layout
    st.markdown("<br><br>", unsafe_allow_html=True) # Push down slightly
    _, col, _ = st.columns([1, 1.2, 1])
    with col:
        st.title("FinTrack Portal 💳")
        st.markdown("Securely manage your capital allocations.")
        
        tab1, tab2 = st.tabs(["🔑 Log In", "📝 Register"])
        
        with tab1:
            with st.form("login_form"):
                log_user = st.text_input("Username")
                log_pass = st.text_input("Password", type="password")
                st.markdown("<br>", unsafe_allow_html=True)
                submit_login = st.form_submit_button("Authenticate User", use_container_width=True)
                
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
                submit_reg = st.form_submit_button("Create Account", use_container_width=True)
                
                if submit_reg:
                    if len(reg_user) < 3 or len(reg_pass) < 5:
                        st.warning("Username must be 3+ chars and password 5+ chars.")
                    elif add_user(reg_user, reg_pass):
                        st.success("Account created successfully! You can now log in.")
                    else:
                        st.error("Username already exists. Try another.")
    st.stop()

# --- 5. Main App UI ---
df = load_data(st.session_state.user_id)

st.sidebar.title(f"👤 {st.session_state.username}")
st.sidebar.markdown("---")
page = st.sidebar.radio("Navigation", ["📊 Dashboard", "➕ Log Expense", "📜 Transaction Ledger"])
st.sidebar.markdown("---")

if "budget_limit" not in st.session_state:
    st.session_state.budget_limit = 25000.0

st.sidebar.subheader("🎯 Monthly Target")
budget_limit = st.sidebar.number_input("Set Budget (Rs.)", min_value=1000.0, value=st.session_state.budget_limit, step=1000.0)
st.session_state.budget_limit = budget_limit

if st.sidebar.button("🚪 Log Out", use_container_width=True):
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.username = None
    st.rerun()

# --- Page Routing ---
if page == "📊 Dashboard":
    st.title("Financial Overview")
    st.markdown("Track your spending habits and budget utilization.")
    
    this_month = date.today().replace(day=1)
    monthly_spend = df[df['Date'] >= this_month]['Amount'].sum() if not df.empty else 0
    
    budget_percentage = min(monthly_spend / budget_limit, 1.0)
    st.progress(budget_percentage)
    
    if monthly_spend > budget_limit:
        st.error(f"⚠️ You have exceeded your budget by Rs. {monthly_spend - budget_limit:,.2f}!")
    else:
        st.success(f"✅ You have Rs. {budget_limit - monthly_spend:,.2f} left for the month.")
        
    st.markdown("---")
    
    if df.empty:
        st.info("No data yet. Head to 'Log Expense' to get started.")
    else:
        today = date.today()
        daily_df = df[df['Date'] == today]
        monthly_df = df[(df['Date'] >= today.replace(day=1))]
        
        # 3 Clean Metric Cards
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Spent Today", f"Rs. {daily_df['Amount'].sum():,.2f}")
        with col2:
            st.metric("Spent This Month", f"Rs. {monthly_df['Amount'].sum():,.2f}")
        with col3:
            avg_daily = monthly_df['Amount'].sum() / today.day
            st.metric("Avg. Daily Spend", f"Rs. {avg_daily:,.2f}")
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Charts (Updated to light theme)
        chart_col1, chart_col2 = st.columns([1, 1.5])
        
        with chart_col1:
            st.subheader("Spending by Category")
            if daily_df.empty and monthly_df.empty:
                st.write("No categories to display.")
            else:
                fig_pie = px.pie(monthly_df, values='Amount', names='Category', hole=0.7, template="plotly_white", 
                                 color_discrete_sequence=px.colors.qualitative.Pastel)
                fig_pie.update_layout(margin=dict(t=0, b=0, l=0, r=0), showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig_pie, use_container_width=True)
                
        with chart_col2:
            st.subheader("Daily Trend")
            if monthly_df.empty:
                st.write("No trends to display.")
            else:
                trend_df = monthly_df.groupby('Date')['Amount'].sum().reset_index()
                fig_bar = px.bar(trend_df, x='Date', y='Amount', template="plotly_white", color_discrete_sequence=['#4f46e5'])
                fig_bar.update_layout(margin=dict(t=0, b=0, l=0, r=0), xaxis_title="", yaxis_title="Amount (Rs.)", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_bar, use_container_width=True)

elif page == "➕ Log Expense":
    st.title("Record a Transaction")
    
    # Center the form nicely
    _, col, _ = st.columns([1, 2, 1])
    with col:
        with st.form("expense_form", clear_on_submit=True):
            exp_date = st.date_input("Date", date.today())
            category = st.selectbox("Category", CATEGORIES)
            amount = st.number_input("Amount (Rs.)", min_value=0.0, format="%.2f", step=100.0)
            description = st.text_input("Note (Optional)")
            st.markdown("<br>", unsafe_allow_html=True)
            submitted = st.form_submit_button("Save Expense", use_container_width=True)
            
            if submitted:
                if amount > 0:
                    save_data(st.session_state.user_id, exp_date, category, amount, description)
                    st.success(f"Successfully recorded Rs. {amount:,.2f} for {category}.")
                else:
                    st.error("Amount must be greater than zero.")

elif page == "📜 Transaction Ledger":
    st.title("Your Records")
    
    if df.empty:
        st.info("Your ledger is empty.")
    else:
        st.download_button("📥 Export as CSV", data=df.to_csv(index=False).encode('utf-8'), 
                           file_name=f'{st.session_state.username}_expenses.csv', mime='text/csv')
        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            search_term = st.text_input("🔍 Search notes...")
        with col2:
            cat_filter = st.multiselect("📂 Filter categories", CATEGORIES, default=CATEGORIES)
            
        filtered_df = df.copy()
        if search_term:
            filtered_df = filtered_df[filtered_df['Description'].str.contains(search_term, case=False, na=False)]
        if cat_filter:
            filtered_df = filtered_df[filtered_df['Category'].isin(cat_filter)]
            
        st.dataframe(filtered_df[['id', 'Date', 'Category', 'Amount', 'Description']].sort_values(by="Date", ascending=False).style.format({'Amount': '{:,.2f}'}), use_container_width=True, hide_index=True)
        
        st.divider()
        st.subheader("Edit or Delete Records")
        
        if not filtered_df.empty:
            selected_id = st.selectbox("Select ID to modify:", options=filtered_df['id'].tolist(), 
                                       format_func=lambda x: f"ID {x}: Rs. {filtered_df[filtered_df['id'] == x].iloc[0]['Amount']}")
            
            if selected_id:
                current_row = filtered_df[filtered_df['id'] == selected_id].iloc[0]
                
                with st.expander("Update Transaction", expanded=True):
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
                            
                        if b2.form_submit_button("🗑️ Delete", use_container_width=True):
                            delete_data(selected_id, st.session_state.user_id)
                            st.success("Deleted successfully.")
                            st.rerun()
