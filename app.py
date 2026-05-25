cat > /mnt/user-data/outputs/clearspend_ai.py << 'PYEOF'
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
import hashlib
from datetime import datetime, date, timedelta
import re
from fpdf import FPDF
from PIL import Image
import pytesseract
from sklearn.linear_model import LinearRegression
import numpy as np
import calendar

# ─── PAGE CONFIG ───────────────────────────────────────────────
st.set_page_config(
    page_title="ClearSpend AI",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── GLOBAL CSS ────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500;600&display=swap');

/* ── Reset & Base ── */
*, *::before, *::after { box-sizing: border-box; }
html, body, [data-testid="stApp"] {
    background: #09090f !important;
    font-family: 'DM Sans', sans-serif;
    color: #e8e6f0;
}
[data-testid="stHeader"] { display: none !important; }
footer { visibility: hidden; }
.stMainBlockContainer, .block-container {
    padding: 2rem 2.5rem !important;
    max-width: 1400px !important;
}

/* ── Typography ── */
h1, h2, h3, h4 {
    font-family: 'Syne', sans-serif !important;
    color: #f0eeff !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #0e0e1a !important;
    border-right: 1px solid #1e1e30 !important;
}
[data-testid="stSidebar"] * { color: #c4c2d4 !important; }
[data-testid="stSidebar"] h3, [data-testid="stSidebar"] strong {
    color: #a78bfa !important;
}
[data-testid="stSidebarNav"] { display: none; }

/* ── Sidebar Radio ── */
div[data-testid="stSidebar"] label {
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.88rem !important;
    color: #9d9bb5 !important;
    padding: 6px 0 !important;
    transition: color 0.2s;
}
div[data-testid="stSidebar"] label:hover { color: #c4b5fd !important; }

/* ── Glass Cards ── */
.glass-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    backdrop-filter: blur(20px);
}
.glass-card-accent {
    background: linear-gradient(135deg, rgba(139,92,246,0.15) 0%, rgba(59,130,246,0.08) 100%);
    border: 1px solid rgba(139,92,246,0.25);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
}

/* ── Stat Chips ── */
.stat-chip {
    display: inline-block;
    background: rgba(139,92,246,0.15);
    border: 1px solid rgba(139,92,246,0.3);
    border-radius: 999px;
    padding: 4px 14px;
    font-size: 0.78rem;
    color: #c4b5fd;
    font-family: 'DM Sans', sans-serif;
    margin-bottom: 0.5rem;
}

/* ── Metric Containers ── */
div[data-testid="metric-container"] {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 14px !important;
    padding: 1.2rem 1.5rem !important;
    transition: border-color 0.2s, background 0.2s;
}
div[data-testid="metric-container"]:hover {
    background: rgba(139,92,246,0.08) !important;
    border-color: rgba(139,92,246,0.25) !important;
}
div[data-testid="metric-container"] label {
    color: #6b6880 !important;
    font-size: 0.78rem !important;
    font-family: 'DM Sans', sans-serif !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 500 !important;
}
div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #e8e6f0 !important;
    font-family: 'Syne', sans-serif !important;
    font-size: 1.8rem !important;
    font-weight: 700 !important;
}
div[data-testid="metric-container"] [data-testid="stMetricDelta"] {
    font-size: 0.78rem !important;
}

/* ── Buttons ── */
div.stButton > button {
    background: linear-gradient(135deg, #7c3aed 0%, #6366f1 100%) !important;
    border: none !important;
    color: #fff !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    padding: 0.65rem 1.4rem !important;
    letter-spacing: 0.03em;
    transition: all 0.25s ease !important;
    box-shadow: 0 4px 20px rgba(124,58,237,0.35) !important;
}
div.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(124,58,237,0.5) !important;
    background: linear-gradient(135deg, #8b5cf6 0%, #818cf8 100%) !important;
}
div.stButton > button:active { transform: translateY(0) !important; }
div.stButton > button * { color: #fff !important; }

/* ── Download buttons ── */
div.stDownloadButton > button {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    color: #c4b5fd !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
}
div.stDownloadButton > button:hover {
    background: rgba(139,92,246,0.15) !important;
    border-color: rgba(139,92,246,0.4) !important;
}

/* ── Inputs & Selects ── */
.stTextInput input, .stNumberInput input, .stDateInput input {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #e8e6f0 !important;
    font-family: 'DM Sans', sans-serif !important;
    transition: border-color 0.2s, box-shadow 0.2s;
}
.stTextInput input:focus, .stNumberInput input:focus {
    border-color: rgba(139,92,246,0.5) !important;
    box-shadow: 0 0 0 3px rgba(124,58,237,0.12) !important;
}
.stSelectbox > div > div, .stMultiSelect > div > div {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #e8e6f0 !important;
}

/* ── Tabs ── */
[data-testid="stTabs"] [data-testid="stTab"] {
    font-family: 'DM Sans', sans-serif !important;
    color: #6b6880 !important;
    font-weight: 500;
    border-bottom: 2px solid transparent !important;
    transition: color 0.2s;
}
[data-testid="stTabs"] [data-testid="stTab"][aria-selected="true"] {
    color: #c4b5fd !important;
    border-bottom: 2px solid #7c3aed !important;
    background: transparent !important;
}

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 12px !important;
}

/* ── Progress bar ── */
[data-testid="stProgressBar"] > div { background: rgba(255,255,255,0.08) !important; border-radius: 999px !important; }
[data-testid="stProgressBar"] > div > div { background: linear-gradient(90deg, #7c3aed, #6366f1) !important; border-radius: 999px !important; }

/* ── Expander ── */
[data-testid="stExpander"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 12px !important;
}
[data-testid="stExpander"] summary { color: #c4b5fd !important; font-family: 'DM Sans', sans-serif !important; }

/* ── Alerts ── */
[data-testid="stAlert"] { border-radius: 12px !important; border: none !important; }

/* ── Forms ── */
[data-testid="stForm"] {
    background: rgba(255,255,255,0.02) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 16px !important;
    padding: 1.5rem !important;
}

/* ── Sidebar number input ── */
.stSidebar .stNumberInput input { font-size: 0.9rem !important; }

/* ── Page Headers ── */
.page-header {
    font-family: 'Syne', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    color: #f0eeff;
    margin-bottom: 0.25rem;
}
.page-subheader {
    font-size: 0.9rem;
    color: #6b6880;
    margin-bottom: 2rem;
    font-family: 'DM Sans', sans-serif;
}

/* ── Divider ── */
hr { border-color: rgba(255,255,255,0.07) !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: #0e0e1a; }
::-webkit-scrollbar-thumb { background: #2e2b40; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #4a4668; }
</style>
""", unsafe_allow_html=True)

# ─── CONSTANTS ─────────────────────────────────────────────────
DB_FILE = "expenses.db"
CATEGORIES = ["Food & Dining", "Transport", "Utilities", "Entertainment", "Shopping", "Health", "Other"]
CATEGORY_ICONS = {
    "Food & Dining": "🍽️", "Transport": "🚗", "Utilities": "⚡",
    "Entertainment": "🎮", "Shopping": "🛍️", "Health": "❤️", "Other": "📦"
}
CATEGORY_COLORS = {
    "Food & Dining": "#f97316", "Transport": "#3b82f6", "Utilities": "#eab308",
    "Entertainment": "#a855f7", "Shopping": "#ec4899", "Health": "#22c55e", "Other": "#6b7280"
}

# ─── DATABASE ──────────────────────────────────────────────────
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS expenses
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
                  Date TEXT NOT NULL, Category TEXT NOT NULL, Amount REAL NOT NULL, Description TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS subscriptions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
                  Title TEXT NOT NULL, Amount REAL NOT NULL, Category TEXT, Last_Logged TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS goals
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
                  Goal_Name TEXT NOT NULL, Target_Amount REAL NOT NULL, Saved_Amount REAL NOT NULL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS splits
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
                  Date TEXT NOT NULL, Description TEXT NOT NULL, Total_Bill REAL NOT NULL,
                  People INTEGER NOT NULL, My_Share REAL NOT NULL, To_Collect REAL NOT NULL, Collected REAL DEFAULT 0)''')
    c.execute('''CREATE TABLE IF NOT EXISTS budgets
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
                  Category TEXT NOT NULL, Monthly_Limit REAL NOT NULL,
                  UNIQUE(user_id, Category))''')
    c.execute('''CREATE TABLE IF NOT EXISTS recurring_income
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
                  Source TEXT NOT NULL, Amount REAL NOT NULL, Frequency TEXT NOT NULL)''')
    conn.commit()
    conn.close()

init_db()

def hash_password(password): return hashlib.sha256(str.encode(password)).hexdigest()
def get_conn(): return sqlite3.connect(DB_FILE)

# ─── AUTH STATE ────────────────────────────────────────────────
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.username = None

# ─── LOGIN PAGE ────────────────────────────────────────────────
if not st.session_state.authenticated:
    st.markdown("""
    <style>
    .stApp { background: #09090f !important; }
    .login-hero {
        background: radial-gradient(ellipse 80% 60% at 50% -10%, rgba(124,58,237,0.25) 0%, transparent 70%);
        min-height: 100vh; display: flex; align-items: center;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    left, spacer, right = st.columns([1.3, 0.2, 1])

    with left:
        st.markdown("""
        <div style='padding: 3rem 2rem;'>
            <div class='stat-chip'>✦ AI-Powered Finance</div>
            <h1 style='font-family: Syne, sans-serif; font-size: 3.8rem; font-weight: 800; color: #f0eeff;
                        line-height: 1.1; margin: 0.75rem 0;'>
                Clear<span style='color: #8b5cf6;'>Spend</span><br>AI
            </h1>
            <p style='font-family: DM Sans, sans-serif; font-size: 1.05rem; color: #6b6880;
                       max-width: 420px; line-height: 1.7; margin: 1.5rem 0 2.5rem;'>
                Intelligent expense tracking powered by machine learning. 
                OCR receipt scanning, predictive budgeting, and real-time 
                financial intelligence — all in one dashboard.
            </p>
            <div style='display: flex; gap: 1rem; flex-wrap: wrap;'>
                <div class='glass-card' style='padding: 1rem 1.5rem; display: inline-block;'>
                    <div style='font-family: Syne, sans-serif; font-size: 1.5rem; font-weight: 700; color: #8b5cf6;'>ML</div>
                    <div style='font-family: DM Sans; font-size: 0.8rem; color: #6b6880;'>Predictive Budget</div>
                </div>
                <div class='glass-card' style='padding: 1rem 1.5rem; display: inline-block;'>
                    <div style='font-family: Syne, sans-serif; font-size: 1.5rem; font-weight: 700; color: #6366f1;'>OCR</div>
                    <div style='font-family: DM Sans; font-size: 0.8rem; color: #6b6880;'>Receipt Scanner</div>
                </div>
                <div class='glass-card' style='padding: 1rem 1.5rem; display: inline-block;'>
                    <div style='font-family: Syne, sans-serif; font-size: 1.5rem; font-weight: 700; color: #a78bfa;'>AI</div>
                    <div style='font-family: DM Sans; font-size: 0.8rem; color: #6b6880;'>Auto-Categorize</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("<br><br>", unsafe_allow_html=True)
        tab1, tab2 = st.tabs(["🔑 Sign In", "📝 Create Account"])
        with tab1:
            with st.form("login_form"):
                st.markdown("<p style='font-family: DM Sans; font-size: 0.78rem; color: #6b6880; text-transform: uppercase; letter-spacing: 0.08em;'>Username</p>", unsafe_allow_html=True)
                log_user = st.text_input("", placeholder="your_username", key="lu", label_visibility="collapsed")
                st.markdown("<p style='font-family: DM Sans; font-size: 0.78rem; color: #6b6880; text-transform: uppercase; letter-spacing: 0.08em;'>Password</p>", unsafe_allow_html=True)
                log_pass = st.text_input("", type="password", placeholder="••••••••", key="lp", label_visibility="collapsed")
                st.markdown("<br>", unsafe_allow_html=True)
                if st.form_submit_button("Sign In →", use_container_width=True):
                    conn = get_conn()
                    c = conn.cursor()
                    c.execute('SELECT id, password FROM users WHERE username = ?', (log_user,))
                    data = c.fetchone()
                    conn.close()
                    if data and data[1] == hash_password(log_pass):
                        st.session_state.authenticated = True
                        st.session_state.user_id = data[0]
                        st.session_state.username = log_user
                        st.rerun()
                    else:
                        st.error("Invalid credentials. Please try again.")

        with tab2:
            with st.form("register_form"):
                st.markdown("<p style='font-family: DM Sans; font-size: 0.78rem; color: #6b6880; text-transform: uppercase; letter-spacing: 0.08em;'>Choose Username</p>", unsafe_allow_html=True)
                reg_user = st.text_input("", placeholder="your_username", key="ru", label_visibility="collapsed")
                st.markdown("<p style='font-family: DM Sans; font-size: 0.78rem; color: #6b6880; text-transform: uppercase; letter-spacing: 0.08em;'>Choose Password</p>", unsafe_allow_html=True)
                reg_pass = st.text_input("", type="password", placeholder="••••••••", key="rp", label_visibility="collapsed")
                st.markdown("<br>", unsafe_allow_html=True)
                if st.form_submit_button("Create Account →", use_container_width=True):
                    if reg_user and reg_pass:
                        try:
                            conn = get_conn()
                            conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (reg_user, hash_password(reg_pass)))
                            conn.commit(); conn.close()
                            st.success("Account created! Sign in now.")
                        except sqlite3.IntegrityError:
                            st.error("Username already taken.")
                    else:
                        st.error("Please fill in all fields.")

    st.markdown("""
    <div style='text-align: center; margin-top: 4rem;'>
        <p style='font-family: DM Sans; font-size: 0.8rem; color: #3a3852;'>
            © 2026 ClearSpend AI · Fahad Shahbaz Kamyana · All rights reserved
        </p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# ─── AUTO SUBSCRIPTIONS ────────────────────────────────────────
def process_subscriptions():
    conn = get_conn()
    curr_month = datetime.now().strftime("%Y-%m")
    subs = pd.read_sql_query("SELECT * FROM subscriptions WHERE user_id = ?", conn, params=(st.session_state.user_id,))
    for _, sub in subs.iterrows():
        if sub['Last_Logged'] != curr_month:
            conn.execute('INSERT INTO expenses (user_id, Date, Category, Amount, Description) VALUES (?, ?, ?, ?, ?)',
                         (st.session_state.user_id, date.today().strftime("%Y-%m-%d"), sub['Category'], sub['Amount'], f"Auto-Sub: {sub['Title']}"))
            conn.execute('UPDATE subscriptions SET Last_Logged = ? WHERE id = ?', (curr_month, sub['id']))
    conn.commit(); conn.close()

process_subscriptions()

# ─── LOAD DATA ─────────────────────────────────────────────────
conn = get_conn()
df = pd.read_sql_query("SELECT * FROM expenses WHERE user_id = ?", conn, params=(st.session_state.user_id,))
conn.close()
if not df.empty:
    df['Date'] = pd.to_datetime(df['Date']).dt.date

# ─── PLOTLY THEME ──────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans", color="#9d9bb5", size=12),
    margin=dict(t=30, b=10, l=10, r=10),
)

# ─── SIDEBAR ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding: 1.5rem 0 0.5rem;'>
        <p style='font-family: Syne, sans-serif; font-size: 1.4rem; font-weight: 800; color: #f0eeff; margin: 0;'>
            Clear<span style='color: #8b5cf6;'>Spend</span>
        </p>
        <p style='font-family: DM Sans; font-size: 0.75rem; color: #4a4668; margin: 0;'>AI Financial Platform</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div style='background: rgba(139,92,246,0.1); border: 1px solid rgba(139,92,246,0.2);
                border-radius: 10px; padding: 0.75rem 1rem; margin: 1rem 0;'>
        <p style='font-family: DM Sans; font-size: 0.72rem; color: #7c3aed; text-transform: uppercase;
                   letter-spacing: 0.08em; margin: 0 0 2px;'>Signed in as</p>
        <p style='font-family: Syne; font-size: 0.95rem; font-weight: 600; color: #c4b5fd; margin: 0;'>
            @{st.session_state.username}
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    page = st.radio("Navigation", [
        "📊 Dashboard",
        "📸 Log Expense",
        "📅 Budget Planner",
        "💹 Analytics",
        "🤝 Shared Expenses",
        "🎯 Goals & Subs",
        "💰 Income Tracker",
        "📜 Master Ledger",
        "📄 Generate Report"
    ], label_visibility="collapsed")

    st.markdown("---")
    st.markdown("<p style='font-family: DM Sans; font-size: 0.75rem; color: #4a4668; text-transform: uppercase; letter-spacing: 0.08em;'>Monthly Target</p>", unsafe_allow_html=True)
    budget_limit = st.number_input("", min_value=1000.0, value=25000.0, step=1000.0,
                                    label_visibility="collapsed",
                                    help="Set your total monthly spending target")
    st.markdown(f"<p style='font-family: DM Sans; font-size: 0.8rem; color: #4a4668;'>Rs. {budget_limit:,.0f} / month</p>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("← Sign Out", use_container_width=True):
        st.session_state.authenticated = False; st.rerun()

    st.markdown("""
    <div style='margin-top: 2rem;'>
        <p style='font-family: DM Sans; font-size: 0.72rem; color: #2e2b40; text-align: center;'>
            © 2026 ClearSpend AI
        </p>
    </div>
    """, unsafe_allow_html=True)

# ─── NLP AUTO-CATEGORIZE ───────────────────────────────────────
def auto_categorize(desc):
    desc = desc.lower()
    if any(w in desc for w in ['uber','bus','fuel','petrol','train','flight','fare','rickshaw','taxi','careem']): return "Transport"
    if any(w in desc for w in ['pizza','lunch','dinner','kfc','cafe','restaurant','food','biryani','chai','breakfast','eat','mcdonalds']): return "Food & Dining"
    if any(w in desc for w in ['electric','bill','wifi','gas','water','rent','internet','sui','wapda']): return "Utilities"
    if any(w in desc for w in ['movie','game','netflix','cinema','concert','spotify','youtube']): return "Entertainment"
    if any(w in desc for w in ['mall','shirt','shoes','grocery','supermarket','clothes','daraz','amazon']): return "Shopping"
    if any(w in desc for w in ['doctor','medicine','pharmacy','hospital','clinic','health','dentist']): return "Health"
    return "Other"

# ═══════════════════════════════════════════════════════════════
# PAGE: DASHBOARD
# ═══════════════════════════════════════════════════════════════
if page == "📊 Dashboard":
    this_month = date.today().replace(day=1)
    monthly_df = df[df['Date'] >= this_month] if not df.empty else pd.DataFrame()
    monthly_spend = monthly_df['Amount'].sum() if not monthly_df.empty else 0
    rem_bal = budget_limit - monthly_spend
    last_month_start = (this_month - timedelta(days=1)).replace(day=1)
    last_month_df = df[(df['Date'] >= last_month_start) & (df['Date'] < this_month)] if not df.empty else pd.DataFrame()
    last_month_spend = last_month_df['Amount'].sum() if not last_month_df.empty else 0
    mom_delta = monthly_spend - last_month_spend

    # Hero Balance Card
    balance_color = "#22c55e" if rem_bal >= 0 else "#ef4444"
    balance_label = "Available Balance" if rem_bal >= 0 else "Over Budget"
    balance_display = f"Rs. {abs(rem_bal):,.2f}"

    st.markdown(f"""
    <div style='background: linear-gradient(135deg, #1a0a3d 0%, #12082b 50%, #0a0a1a 100%);
                border: 1px solid rgba(139,92,246,0.3); border-radius: 20px; padding: 2.5rem 3rem;
                margin-bottom: 2rem; position: relative; overflow: hidden;'>
        <div style='position: absolute; top: -40px; right: -40px; width: 200px; height: 200px;
                    background: radial-gradient(circle, rgba(124,58,237,0.3) 0%, transparent 70%);
                    border-radius: 50%;'></div>
        <div style='position: absolute; bottom: -60px; left: 30%; width: 300px; height: 300px;
                    background: radial-gradient(circle, rgba(99,102,241,0.15) 0%, transparent 70%);
                    border-radius: 50%;'></div>
        <div style='position: relative; z-index: 1;'>
            <p style='font-family: DM Sans; font-size: 0.78rem; color: #6b6880; text-transform: uppercase;
                       letter-spacing: 0.1em; margin: 0 0 0.75rem;'>{balance_label} · {date.today().strftime("%B %Y")}</p>
            <h1 style='font-family: Syne, sans-serif; font-size: 3.5rem; font-weight: 800; color: {balance_color};
                        margin: 0 0 0.5rem; text-shadow: 0 0 40px {balance_color}40;'>{balance_display}</h1>
            <p style='font-family: DM Sans; font-size: 0.9rem; color: #4a4668; margin: 0;'>
                Rs. {monthly_spend:,.2f} spent of Rs. {budget_limit:,.2f} target
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Metrics Row
    c1, c2, c3, c4 = st.columns(4)

    # AI Prediction
    pred_spend = 0
    if not df.empty:
        daily_totals = df.groupby('Date')['Amount'].sum().reset_index()
        daily_totals['DaysFromStart'] = (pd.to_datetime(daily_totals['Date']) - pd.to_datetime(daily_totals['Date']).min()).dt.days
        if len(daily_totals) > 2:
            model = LinearRegression()
            model.fit(daily_totals[['DaysFromStart']], daily_totals['Amount'])
            next_days = np.array([[daily_totals['DaysFromStart'].max() + i] for i in range(1, 8)])
            predictions = model.predict(next_days)
            pred_spend = max(sum([p for p in predictions if p > 0]), 0)

    c1.metric("Spent This Month", f"Rs. {monthly_spend:,.0f}",
              delta=f"Rs. {abs(mom_delta):,.0f} {'▲' if mom_delta > 0 else '▼'} vs last month" if last_month_spend > 0 else None)
    c2.metric("AI Forecast (7d)", f"Rs. {pred_spend:,.0f}", delta="ML prediction")
    c3.metric("Total Transactions", len(df) if not df.empty else 0)
    c4.metric("Avg Daily Spend", f"Rs. {monthly_spend/max(date.today().day,1):,.0f}" if monthly_spend > 0 else "Rs. 0")

    st.markdown("<br>", unsafe_allow_html=True)

    if not df.empty and not monthly_df.empty:
        ch1, ch2 = st.columns([1.5, 1])

        with ch1:
            # Monthly Spend Trend
            monthly_df_copy = df.copy()
            monthly_df_copy['Date'] = pd.to_datetime(monthly_df_copy['Date'])
            trend = monthly_df_copy[monthly_df_copy['Date'] >= pd.Timestamp(this_month)].groupby('Date')['Amount'].sum().reset_index()

            if not trend.empty:
                fig_line = go.Figure()
                fig_line.add_trace(go.Scatter(
                    x=trend['Date'], y=trend['Amount'],
                    fill='tozeroy', fillcolor='rgba(124,58,237,0.12)',
                    line=dict(color='#8b5cf6', width=2.5),
                    mode='lines+markers',
                    marker=dict(size=6, color='#a78bfa', line=dict(width=2, color='#7c3aed')),
                    hovertemplate="<b>%{x|%b %d}</b><br>Rs. %{y:,.0f}<extra></extra>"
                ))
                fig_line.update_layout(
                    **PLOTLY_LAYOUT,
                    title=dict(text="Daily Spend This Month", font=dict(family="Syne", size=15, color="#c4b5fd")),
                    xaxis=dict(showgrid=False, color='#4a4668', tickfont=dict(size=11)),
                    yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.04)', color='#4a4668', tickfont=dict(size=11)),
                    height=280
                )
                st.plotly_chart(fig_line, use_container_width=True)

        with ch2:
            # Donut Chart
            cat_spend = monthly_df.groupby('Category')['Amount'].sum().reset_index()
            colors = [CATEGORY_COLORS.get(c, '#6b7280') for c in cat_spend['Category']]
            fig_donut = go.Figure(data=[go.Pie(
                labels=cat_spend['Category'],
                values=cat_spend['Amount'],
                hole=0.65,
                marker=dict(colors=colors, line=dict(color='#09090f', width=2)),
                textinfo='none',
                hovertemplate="<b>%{label}</b><br>Rs. %{value:,.0f}<br>%{percent}<extra></extra>"
            )])
            fig_donut.add_annotation(
                text=f"<b>Rs. {monthly_spend:,.0f}</b><br><span style='font-size:10px'>This Month</span>",
                x=0.5, y=0.5, showarrow=False, font=dict(size=13, color="#c4b5fd", family="Syne")
            )
            fig_donut.update_layout(
                **PLOTLY_LAYOUT,
                title=dict(text="Spend Breakdown", font=dict(family="Syne", size=15, color="#c4b5fd")),
                showlegend=True,
                legend=dict(font=dict(size=11, color="#9d9bb5"), bgcolor="rgba(0,0,0,0)"),
                height=280
            )
            st.plotly_chart(fig_donut, use_container_width=True)

        # Recent Transactions
        st.markdown("### 🕐 Recent Transactions")
        recent = df.sort_values(by="Date", ascending=False).head(8)
        for _, row in recent.iterrows():
            icon = CATEGORY_ICONS.get(row['Category'], "📦")
            col = CATEGORY_COLORS.get(row['Category'], '#6b7280')
            desc = str(row['Description'])[:35] if pd.notna(row['Description']) else row['Category']
            st.markdown(f"""
            <div style='display: flex; align-items: center; justify-content: space-between;
                        padding: 0.75rem 1rem; background: rgba(255,255,255,0.02);
                        border: 1px solid rgba(255,255,255,0.05); border-radius: 10px; margin-bottom: 6px;
                        transition: background 0.2s;'>
                <div style='display: flex; align-items: center; gap: 1rem;'>
                    <div style='width: 36px; height: 36px; background: {col}20; border-radius: 8px;
                                display: flex; align-items: center; justify-content: center; font-size: 1rem;'>
                        {icon}
                    </div>
                    <div>
                        <p style='font-family: DM Sans; font-size: 0.88rem; color: #e8e6f0; margin: 0;'>{desc}</p>
                        <p style='font-family: DM Sans; font-size: 0.75rem; color: #4a4668; margin: 0;'>
                            {row['Category']} · {row['Date']}
                        </p>
                    </div>
                </div>
                <div style='font-family: Syne; font-size: 1rem; font-weight: 600; color: #e8e6f0;'>
                    Rs. {row['Amount']:,.0f}
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Budget Progress
        st.markdown("<br>### 📊 Budget Usage", unsafe_allow_html=True)
        pct = min(monthly_spend / budget_limit, 1.0)
        pct_color = "#22c55e" if pct < 0.6 else ("#f59e0b" if pct < 0.85 else "#ef4444")
        st.markdown(f"""
        <div style='background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07);
                    border-radius: 12px; padding: 1.25rem 1.5rem; margin-bottom: 1rem;'>
            <div style='display: flex; justify-content: space-between; margin-bottom: 0.75rem;'>
                <span style='font-family: DM Sans; font-size: 0.85rem; color: #9d9bb5;'>Monthly Budget</span>
                <span style='font-family: Syne; font-size: 0.9rem; font-weight: 600; color: {pct_color};'>{pct*100:.1f}%</span>
            </div>
            <div style='background: rgba(255,255,255,0.08); border-radius: 999px; height: 8px; overflow: hidden;'>
                <div style='background: linear-gradient(90deg, {pct_color}, {pct_color}aa);
                            height: 100%; width: {pct*100:.1f}%; border-radius: 999px;
                            transition: width 0.5s ease;'></div>
            </div>
            <p style='font-family: DM Sans; font-size: 0.78rem; color: #4a4668; margin: 0.75rem 0 0;'>
                Rs. {monthly_spend:,.0f} of Rs. {budget_limit:,.0f} used
            </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style='text-align: center; padding: 4rem 2rem;'>
            <p style='font-size: 3rem; margin-bottom: 1rem;'>📭</p>
            <p style='font-family: Syne; font-size: 1.2rem; color: #4a4668;'>No expenses logged yet.</p>
            <p style='font-family: DM Sans; font-size: 0.9rem; color: #3a3852;'>Head to "Log Expense" to get started.</p>
        </div>
        """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# PAGE: LOG EXPENSE
# ═══════════════════════════════════════════════════════════════
elif page == "📸 Log Expense":
    st.markdown("<p class='page-header'>Log Expense</p><p class='page-subheader'>Manually enter or scan a receipt with OCR</p>", unsafe_allow_html=True)

    t1, t2 = st.tabs(["✍️ Manual Entry", "📸 OCR Receipt Scanner"])

    with t1:
        with st.form("manual_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                exp_date = st.date_input("Date", date.today())
                amount = st.number_input("Amount (Rs.)", min_value=0.0, format="%.2f", step=100.0)
            with c2:
                desc = st.text_input("Description", placeholder="e.g. Uber to office, KFC lunch...")
                auto_cat = auto_categorize(desc) if desc else CATEGORIES[0]
                category = st.selectbox("Category", CATEGORIES,
                                         index=CATEGORIES.index(auto_cat) if auto_cat in CATEGORIES else 0,
                                         help="AI auto-selects based on your description")

            if desc:
                st.markdown(f"""
                <div style='background: rgba(139,92,246,0.1); border: 1px solid rgba(139,92,246,0.2);
                            border-radius: 8px; padding: 8px 14px; margin-bottom: 0.5rem;'>
                    <p style='font-family: DM Sans; font-size: 0.8rem; color: #a78bfa; margin: 0;'>
                        🤖 AI suggests: <strong>{auto_cat}</strong> {CATEGORY_ICONS.get(auto_cat, "")}
                    </p>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            if st.form_submit_button("💾 Save Transaction", use_container_width=True):
                if amount > 0:
                    conn = get_conn()
                    conn.execute('INSERT INTO expenses (user_id, Date, Category, Amount, Description) VALUES (?, ?, ?, ?, ?)',
                                 (st.session_state.user_id, str(exp_date), category, amount, desc))
                    conn.commit(); conn.close()
                    st.success(f"✓ Logged Rs. {amount:,.2f} under {category} {CATEGORY_ICONS.get(category, '')}")
                    st.rerun()
                else:
                    st.error("Amount must be greater than zero.")

    with t2:
        st.markdown("""
        <div class='glass-card-accent'>
            <p style='font-family: Syne; font-size: 1rem; font-weight: 600; color: #c4b5fd; margin: 0 0 0.5rem;'>
                📸 Computer Vision Receipt Scanner
            </p>
            <p style='font-family: DM Sans; font-size: 0.85rem; color: #6b6880; margin: 0;'>
                Upload a receipt image. Tesseract OCR will extract the total amount automatically.
            </p>
        </div>
        """, unsafe_allow_html=True)
        uploaded_file = st.file_uploader("Upload receipt image", type=['png', 'jpg', 'jpeg'])
        if uploaded_file:
            img_col, res_col = st.columns([1, 1])
            with img_col:
                image = Image.open(uploaded_file)
                st.image(image, caption="Uploaded Receipt", width=280)
            with res_col:
                if st.button("🔍 Scan with OCR Engine", use_container_width=True):
                    with st.spinner("Extracting text via Tesseract OCR..."):
                        try:
                            text = pytesseract.image_to_string(image)
                            amounts = re.findall(r'\d+\.\d{2}|\b\d{3,5}\b', text)
                            if amounts:
                                max_amt = max([float(a) for a in amounts])
                                st.success(f"💡 Detected Amount: **Rs. {max_amt:,.2f}**")
                                st.info("Verify this amount and use Manual Entry to log it officially.")
                                with st.expander("Raw OCR Text"):
                                    st.code(text)
                            else:
                                st.warning("No amount detected. Ensure image is clear and well-lit.")
                        except Exception:
                            st.error("OCR error. Make sure Tesseract is installed on the server.")

# ═══════════════════════════════════════════════════════════════
# PAGE: BUDGET PLANNER
# ═══════════════════════════════════════════════════════════════
elif page == "📅 Budget Planner":
    st.markdown("<p class='page-header'>Budget Planner</p><p class='page-subheader'>Set category-level limits and track compliance</p>", unsafe_allow_html=True)

    conn = get_conn()
    this_month = date.today().replace(day=1)
    monthly_df = df[df['Date'] >= this_month] if not df.empty else pd.DataFrame()

    col1, col2 = st.columns([1, 1.5])
    with col1:
        st.markdown("### Set Category Budget")
        with st.form("budget_form", clear_on_submit=True):
            b_cat = st.selectbox("Category", CATEGORIES)
            b_limit = st.number_input("Monthly Limit (Rs.)", min_value=0.0, step=500.0)
            if st.form_submit_button("Save Limit", use_container_width=True):
                conn.execute('INSERT OR REPLACE INTO budgets (user_id, Category, Monthly_Limit) VALUES (?, ?, ?)',
                             (st.session_state.user_id, b_cat, b_limit))
                conn.commit()
                st.success(f"Budget set for {b_cat}: Rs. {b_limit:,.0f}/mo")

    with col2:
        st.markdown("### Category Breakdown")
        budgets = pd.read_sql_query("SELECT * FROM budgets WHERE user_id = ?", conn, params=(st.session_state.user_id,))

        for cat in CATEGORIES:
            spent = monthly_df[monthly_df['Category'] == cat]['Amount'].sum() if not monthly_df.empty else 0
            limit_row = budgets[budgets['Category'] == cat]
            limit = limit_row['Monthly_Limit'].values[0] if not limit_row.empty else None

            icon = CATEGORY_ICONS.get(cat, "📦")
            col_hex = CATEGORY_COLORS.get(cat, '#6b7280')

            if limit:
                pct = min(spent / limit, 1.0)
                pct_color = "#22c55e" if pct < 0.6 else ("#f59e0b" if pct < 0.85 else "#ef4444")
                status = "✓ On track" if pct < 0.85 else ("⚠ Approaching" if pct < 1.0 else "🚨 Over budget")
                st.markdown(f"""
                <div style='background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.06);
                            border-radius: 12px; padding: 1rem 1.25rem; margin-bottom: 8px;'>
                    <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;'>
                        <span style='font-family: DM Sans; font-size: 0.88rem; color: #c4b5fd;'>{icon} {cat}</span>
                        <div style='text-align: right;'>
                            <span style='font-family: Syne; font-size: 0.9rem; font-weight: 600; color: {pct_color};'>
                                Rs. {spent:,.0f}
                            </span>
                            <span style='font-family: DM Sans; font-size: 0.78rem; color: #4a4668;'> / Rs. {limit:,.0f}</span>
                        </div>
                    </div>
                    <div style='background: rgba(255,255,255,0.06); border-radius: 999px; height: 6px; overflow: hidden;'>
                        <div style='background: {pct_color}; height: 100%; width: {pct*100:.1f}%; border-radius: 999px;'></div>
                    </div>
                    <p style='font-family: DM Sans; font-size: 0.73rem; color: #4a4668; margin: 6px 0 0;'>{status}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style='background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.04);
                            border-radius: 12px; padding: 0.85rem 1.25rem; margin-bottom: 8px;'>
                    <div style='display: flex; justify-content: space-between; align-items: center;'>
                        <span style='font-family: DM Sans; font-size: 0.85rem; color: #4a4668;'>{icon} {cat}</span>
                        <span style='font-family: DM Sans; font-size: 0.78rem; color: #3a3852;'>No limit set · Rs. {spent:,.0f} spent</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    conn.close()

# ═══════════════════════════════════════════════════════════════
# PAGE: ANALYTICS
# ═══════════════════════════════════════════════════════════════
elif page == "💹 Analytics":
    st.markdown("<p class='page-header'>Analytics</p><p class='page-subheader'>Deep insights into your spending patterns</p>", unsafe_allow_html=True)

    if df.empty:
        st.info("Log some expenses to unlock analytics.")
    else:
        df_copy = df.copy()
        df_copy['Date'] = pd.to_datetime(df_copy['Date'])
        df_copy['Month'] = df_copy['Date'].dt.to_period('M').astype(str)
        df_copy['DayOfWeek'] = df_copy['Date'].dt.day_name()
        df_copy['Week'] = df_copy['Date'].dt.isocalendar().week.astype(int)

        r1c1, r1c2 = st.columns(2)

        with r1c1:
            # Monthly trend bar chart
            monthly_trend = df_copy.groupby('Month')['Amount'].sum().reset_index().tail(6)
            fig_bar = go.Figure(go.Bar(
                x=monthly_trend['Month'], y=monthly_trend['Amount'],
                marker_color='#7c3aed', marker_line_width=0,
                hovertemplate="<b>%{x}</b><br>Rs. %{y:,.0f}<extra></extra>"
            ))
            fig_bar.update_layout(**PLOTLY_LAYOUT,
                title=dict(text="Monthly Spend (Last 6 Months)", font=dict(family="Syne", size=14, color="#c4b5fd")),
                xaxis=dict(showgrid=False, color='#4a4668'),
                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.04)', color='#4a4668'),
                height=280, bargap=0.35)
            st.plotly_chart(fig_bar, use_container_width=True)

        with r1c2:
            # Day of week heatmap
            dow_order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
            dow_spend = df_copy.groupby('DayOfWeek')['Amount'].mean().reindex(dow_order).fillna(0).reset_index()
            fig_dow = go.Figure(go.Bar(
                x=dow_spend['DayOfWeek'], y=dow_spend['Amount'],
                marker_color=['#6366f1' if d in ['Saturday','Sunday'] else '#4a4668' for d in dow_spend['DayOfWeek']],
                hovertemplate="<b>%{x}</b><br>Avg Rs. %{y:,.0f}<extra></extra>"
            ))
            fig_dow.update_layout(**PLOTLY_LAYOUT,
                title=dict(text="Avg Spend by Day of Week", font=dict(family="Syne", size=14, color="#c4b5fd")),
                xaxis=dict(showgrid=False, color='#4a4668', tickangle=-30),
                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.04)', color='#4a4668'),
                height=280, bargap=0.35)
            st.plotly_chart(fig_dow, use_container_width=True)

        r2c1, r2c2 = st.columns(2)

        with r2c1:
            # Category trend over months
            cat_monthly = df_copy.groupby(['Month','Category'])['Amount'].sum().reset_index().tail(42)
            fig_area = px.bar(cat_monthly, x='Month', y='Amount', color='Category',
                              color_discrete_map=CATEGORY_COLORS, barmode='stack',
                              template="plotly_dark")
            fig_area.update_layout(**PLOTLY_LAYOUT,
                title=dict(text="Spend by Category Over Time", font=dict(family="Syne", size=14, color="#c4b5fd")),
                xaxis=dict(showgrid=False, color='#4a4668'),
                yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.04)', color='#4a4668'),
                legend=dict(font=dict(size=10, color='#9d9bb5'), bgcolor='rgba(0,0,0,0)'),
                height=300)
            st.plotly_chart(fig_area, use_container_width=True)

        with r2c2:
            # Top spending description tags
            if 'Description' in df_copy.columns:
                top_desc = df_copy.dropna(subset=['Description']).groupby('Description')['Amount'].sum()\
                           .sort_values(ascending=False).head(8).reset_index()
                fig_h = go.Figure(go.Bar(
                    x=top_desc['Amount'], y=top_desc['Description'],
                    orientation='h', marker_color='#a855f7',
                    hovertemplate="<b>%{y}</b><br>Rs. %{x:,.0f}<extra></extra>"
                ))
                fig_h.update_layout(**PLOTLY_LAYOUT,
                    title=dict(text="Top Spending Items", font=dict(family="Syne", size=14, color="#c4b5fd")),
                    xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.04)', color='#4a4668'),
                    yaxis=dict(showgrid=False, color='#9d9bb5', autorange='reversed'),
                    height=300)
                st.plotly_chart(fig_h, use_container_width=True)

        # Summary Statistics
        st.markdown("### 📐 Statistical Summary")
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Highest Single Expense", f"Rs. {df['Amount'].max():,.0f}")
        s2.metric("Average Transaction", f"Rs. {df['Amount'].mean():,.0f}")
        s3.metric("Total All Time", f"Rs. {df['Amount'].sum():,.0f}")
        s4.metric("Most Spent Category", df.groupby('Category')['Amount'].sum().idxmax())

# ═══════════════════════════════════════════════════════════════
# PAGE: SHARED EXPENSES
# ═══════════════════════════════════════════════════════════════
elif page == "🤝 Shared Expenses":
    st.markdown("<p class='page-header'>Shared Expenses</p><p class='page-subheader'>Split bills and track receivables effortlessly</p>", unsafe_allow_html=True)

    col1, col2 = st.columns([1.1, 1])

    with col1:
        st.markdown("### Log a Shared Bill")
        with st.form("split_form", clear_on_submit=True):
            s_date = st.date_input("Date", date.today())
            s_desc = st.text_input("Description", placeholder="Corporate lunch, taxi fare...")
            s_cat = st.selectbox("Category (for your share)", CATEGORIES)
            c_a, c_b = st.columns(2)
            with c_a: s_total = st.number_input("Total Amount Paid (Rs.)", min_value=0.0, step=100.0)
            with c_b: s_people = st.number_input("Total People (incl. you)", min_value=2, value=2, step=1)

            if s_total > 0 and s_people > 1:
                my_share_preview = s_total / s_people
                to_collect_preview = s_total - my_share_preview
                st.markdown(f"""
                <div style='background: rgba(99,102,241,0.1); border: 1px solid rgba(99,102,241,0.2);
                            border-radius: 8px; padding: 10px 14px; margin: 0.5rem 0;'>
                    <p style='font-family: DM Sans; font-size: 0.82rem; color: #818cf8; margin: 0;'>
                        Your share: <strong>Rs. {my_share_preview:,.2f}</strong> &nbsp;·&nbsp;
                        To collect: <strong>Rs. {to_collect_preview:,.2f}</strong>
                    </p>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            if st.form_submit_button("Split & Log", use_container_width=True):
                if s_total > 0:
                    my_share = s_total / s_people
                    to_collect = s_total - my_share
                    conn = get_conn()
                    c = conn.cursor()
                    c.execute('INSERT INTO expenses (user_id, Date, Category, Amount, Description) VALUES (?, ?, ?, ?, ?)',
                              (st.session_state.user_id, str(s_date), s_cat, my_share, f"{s_desc} (My Share)"))
                    c.execute('INSERT INTO splits (user_id, Date, Description, Total_Bill, People, My_Share, To_Collect, Collected) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                              (st.session_state.user_id, str(s_date), s_desc, s_total, s_people, my_share, to_collect, 0))
                    conn.commit(); conn.close()
                    st.success(f"Split! Your share Rs. {my_share:,.2f} logged. Rs. {to_collect:,.2f} pending collection.")
                    st.rerun()

    with col2:
        st.markdown("### Pending Collections")
        conn = get_conn()
        splits_df = pd.read_sql_query("SELECT * FROM splits WHERE user_id = ? AND Collected < To_Collect", conn, params=(st.session_state.user_id,))

        if splits_df.empty:
            st.markdown("""
            <div style='text-align: center; padding: 2rem;'>
                <p style='font-size: 2.5rem;'>✅</p>
                <p style='font-family: DM Sans; color: #4a4668;'>No outstanding receivables!</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            total_pending = (splits_df['To_Collect'] - splits_df['Collected']).sum()
            st.metric("Total Outstanding", f"Rs. {total_pending:,.2f}")
            st.markdown("<br>", unsafe_allow_html=True)
            for _, row in splits_df.iterrows():
                remaining = row['To_Collect'] - row['Collected']
                with st.expander(f"📌 {row['Description']} · Rs. {remaining:,.0f} pending"):
                    st.write(f"**Date:** {row['Date']} | **Total:** Rs. {row['Total_Bill']:,.0f} | **People:** {row['People']}")
                    with st.form(f"col_{row['id']}"):
                        amt = st.number_input("Amount Received", min_value=0.0, max_value=float(remaining), value=float(remaining))
                        if st.form_submit_button("Mark Received"):
                            conn.execute("UPDATE splits SET Collected = Collected + ? WHERE id = ?", (amt, row['id']))
                            conn.commit()
                            st.success(f"Recorded Rs. {amt:,.2f}"); st.rerun()
        conn.close()

# ═══════════════════════════════════════════════════════════════
# PAGE: GOALS & SUBSCRIPTIONS
# ═══════════════════════════════════════════════════════════════
elif page == "🎯 Goals & Subs":
    st.markdown("<p class='page-header'>Goals & Subscriptions</p><p class='page-subheader'>Automate recurring bills and track savings goals</p>", unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["🔄 Subscriptions", "🎯 Savings Goals"])

    with tab1:
        c1, c2 = st.columns([1, 1.5])
        with c1:
            with st.form("sub_form", clear_on_submit=True):
                s_title = st.text_input("Service Name", placeholder="Netflix, Gym, Internet...")
                s_amt = st.number_input("Monthly Cost (Rs.)", min_value=0.0, step=100.0)
                s_cat = st.selectbox("Category", CATEGORIES)
                if st.form_submit_button("Add Subscription", use_container_width=True):
                    if s_title and s_amt > 0:
                        conn = get_conn()
                        conn.execute('INSERT INTO subscriptions (user_id, Title, Amount, Category, Last_Logged) VALUES (?, ?, ?, ?, ?)',
                                     (st.session_state.user_id, s_title, s_amt, s_cat, "Never"))
                        conn.commit(); conn.close()
                        st.success("Subscription active — auto-logs monthly!"); st.rerun()

        with c2:
            conn = get_conn()
            subs = pd.read_sql_query("SELECT id, Title, Amount, Category FROM subscriptions WHERE user_id = ?", conn, params=(st.session_state.user_id,))
            conn.close()
            if not subs.empty:
                total_subs = subs['Amount'].sum()
                st.metric("Total Monthly Subscriptions", f"Rs. {total_subs:,.0f}")
                st.markdown("<br>", unsafe_allow_html=True)
                for _, row in subs.iterrows():
                    icon = CATEGORY_ICONS.get(row['Category'], "📦")
                    st.markdown(f"""
                    <div style='display: flex; justify-content: space-between; align-items: center;
                                background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.06);
                                border-radius: 10px; padding: 0.75rem 1rem; margin-bottom: 6px;'>
                        <div>
                            <p style='font-family: DM Sans; font-size: 0.88rem; color: #c4b5fd; margin: 0;'>{icon} {row['Title']}</p>
                            <p style='font-family: DM Sans; font-size: 0.75rem; color: #4a4668; margin: 0;'>{row['Category']}</p>
                        </div>
                        <p style='font-family: Syne; font-size: 0.95rem; font-weight: 600; color: #e8e6f0; margin: 0;'>
                            Rs. {row['Amount']:,.0f}/mo
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No subscriptions added yet.")

    with tab2:
        c1, c2 = st.columns([1, 1.5])
        with c1:
            with st.form("goal_form", clear_on_submit=True):
                g_title = st.text_input("Goal Name", placeholder="Vacation Fund, New Laptop...")
                g_target = st.number_input("Target Amount (Rs.)", min_value=0.0, step=1000.0)
                if st.form_submit_button("Create Goal", use_container_width=True):
                    if g_title and g_target > 0:
                        conn = get_conn()
                        conn.execute('INSERT INTO goals (user_id, Goal_Name, Target_Amount, Saved_Amount) VALUES (?, ?, ?, 0)',
                                     (st.session_state.user_id, g_title, g_target))
                        conn.commit(); conn.close()
                        st.success("Goal created!"); st.rerun()

        with c2:
            conn = get_conn()
            goals = pd.read_sql_query("SELECT id, Goal_Name, Target_Amount, Saved_Amount FROM goals WHERE user_id = ?", conn, params=(st.session_state.user_id,))
            if not goals.empty:
                for _, g in goals.iterrows():
                    pct = min(g['Saved_Amount'] / g['Target_Amount'], 1.0) if g['Target_Amount'] > 0 else 0
                    remaining = g['Target_Amount'] - g['Saved_Amount']
                    pct_color = "#22c55e" if pct >= 1.0 else "#7c3aed"
                    st.markdown(f"""
                    <div style='background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07);
                                border-radius: 14px; padding: 1.25rem 1.5rem; margin-bottom: 1rem;'>
                        <div style='display: flex; justify-content: space-between; margin-bottom: 8px;'>
                            <p style='font-family: Syne; font-size: 1rem; font-weight: 600; color: #f0eeff; margin: 0;'>
                                🎯 {g['Goal_Name']}
                            </p>
                            <span style='font-family: DM Sans; font-size: 0.8rem; color: {pct_color};'>{pct*100:.0f}%</span>
                        </div>
                        <div style='background: rgba(255,255,255,0.06); border-radius: 999px; height: 8px; margin-bottom: 8px; overflow: hidden;'>
                            <div style='background: linear-gradient(90deg, {pct_color}, {pct_color}aa);
                                        height: 100%; width: {pct*100:.1f}%; border-radius: 999px;'></div>
                        </div>
                        <p style='font-family: DM Sans; font-size: 0.8rem; color: #6b6880; margin: 0;'>
                            Rs. {g['Saved_Amount']:,.0f} saved · Rs. {max(remaining,0):,.0f} to go
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                    dep_col, _ = st.columns([1, 2])
                    with dep_col:
                        if st.button(f"+ Rs. 1,000 to '{g['Goal_Name']}'", key=f"goal_{g['id']}", use_container_width=True):
                            conn.execute('UPDATE goals SET Saved_Amount = Saved_Amount + 1000 WHERE id = ?', (g['id'],))
                            conn.commit(); st.rerun()
            else:
                st.info("No savings goals created yet.")
            conn.close()

# ═══════════════════════════════════════════════════════════════
# PAGE: INCOME TRACKER (NEW)
# ═══════════════════════════════════════════════════════════════
elif page == "💰 Income Tracker":
    st.markdown("<p class='page-header'>Income Tracker</p><p class='page-subheader'>Log income sources and view net cash flow</p>", unsafe_allow_html=True)

    conn = get_conn()
    c1, c2 = st.columns([1, 1.5])

    with c1:
        with st.form("income_form", clear_on_submit=True):
            i_source = st.text_input("Income Source", placeholder="Salary, Freelance, Rent...")
            i_amount = st.number_input("Amount (Rs.)", min_value=0.0, step=1000.0)
            i_freq = st.selectbox("Frequency", ["Monthly", "Weekly", "One-time", "Quarterly"])
            if st.form_submit_button("Add Income Source", use_container_width=True):
                if i_source and i_amount > 0:
                    conn.execute('INSERT INTO recurring_income (user_id, Source, Amount, Frequency) VALUES (?, ?, ?, ?)',
                                 (st.session_state.user_id, i_source, i_amount, i_freq))
                    conn.commit()
                    st.success(f"Added: {i_source} — Rs. {i_amount:,.0f}"); st.rerun()

    with c2:
        incomes = pd.read_sql_query("SELECT * FROM recurring_income WHERE user_id = ?", conn, params=(st.session_state.user_id,))

        if not incomes.empty:
            monthly_income = incomes[incomes['Frequency'] == 'Monthly']['Amount'].sum()
            monthly_income += incomes[incomes['Frequency'] == 'Weekly']['Amount'].sum() * 4.33
            monthly_income += incomes[incomes['Frequency'] == 'Quarterly']['Amount'].sum() / 3

            this_month = date.today().replace(day=1)
            monthly_spend = df[df['Date'] >= this_month]['Amount'].sum() if not df.empty else 0
            net_flow = monthly_income - monthly_spend
            net_color = "#22c55e" if net_flow >= 0 else "#ef4444"
            net_label = "Net Positive" if net_flow >= 0 else "Net Deficit"

            m1, m2, m3 = st.columns(3)
            m1.metric("Est. Monthly Income", f"Rs. {monthly_income:,.0f}")
            m2.metric("Monthly Expenses", f"Rs. {monthly_spend:,.0f}")
            m3.metric(net_label, f"Rs. {abs(net_flow):,.0f}")

            st.markdown("<br>", unsafe_allow_html=True)
            for _, row in incomes.iterrows():
                st.markdown(f"""
                <div style='display: flex; justify-content: space-between; align-items: center;
                            background: rgba(34,197,94,0.05); border: 1px solid rgba(34,197,94,0.15);
                            border-radius: 10px; padding: 0.75rem 1rem; margin-bottom: 6px;'>
                    <div>
                        <p style='font-family: DM Sans; font-size: 0.88rem; color: #86efac; margin: 0;'>💚 {row['Source']}</p>
                        <p style='font-family: DM Sans; font-size: 0.75rem; color: #4a4668; margin: 0;'>{row['Frequency']}</p>
                    </div>
                    <p style='font-family: Syne; font-size: 0.95rem; font-weight: 600; color: #22c55e; margin: 0;'>
                        + Rs. {row['Amount']:,.0f}
                    </p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("Add your income sources to see net cash flow.")
    conn.close()

# ═══════════════════════════════════════════════════════════════
# PAGE: MASTER LEDGER
# ═══════════════════════════════════════════════════════════════
elif page == "📜 Master Ledger":
    st.markdown("<p class='page-header'>Master Ledger</p><p class='page-subheader'>Complete transaction history with search and filter</p>", unsafe_allow_html=True)

    if df.empty:
        st.info("Your ledger is empty. Start logging expenses!")
    else:
        s1, s2, s3 = st.columns([1.5, 1, 1])
        with s1: search_term = st.text_input("🔍 Search transactions...", placeholder="Search by description")
        with s2: cat_filter = st.multiselect("Filter by category", CATEGORIES, default=CATEGORIES)
        with s3:
            date_range = st.selectbox("Time Range", ["All Time", "This Month", "Last 30 Days", "Last 90 Days"])

        filtered = df.copy()
        if search_term:
            filtered = filtered[filtered['Description'].str.contains(search_term, case=False, na=False)]
        if cat_filter:
            filtered = filtered[filtered['Category'].isin(cat_filter)]
        if date_range == "This Month":
            filtered = filtered[filtered['Date'] >= date.today().replace(day=1)]
        elif date_range == "Last 30 Days":
            filtered = filtered[filtered['Date'] >= date.today() - timedelta(days=30)]
        elif date_range == "Last 90 Days":
            filtered = filtered[filtered['Date'] >= date.today() - timedelta(days=90)]

        f_total = filtered['Amount'].sum()
        f_count = len(filtered)
        st.markdown(f"""
        <div style='display: flex; gap: 1.5rem; margin-bottom: 1.5rem;'>
            <div class='stat-chip'>📊 {f_count} transactions</div>
            <div class='stat-chip'>💸 Rs. {f_total:,.0f} total</div>
        </div>
        """, unsafe_allow_html=True)

        st.download_button("📥 Export to CSV", data=filtered.to_csv(index=False).encode('utf-8'),
                           file_name=f'{st.session_state.username}_expenses.csv', mime='text/csv')

        st.markdown("<br>", unsafe_allow_html=True)
        display = filtered[['Date','Category','Amount','Description']].sort_values(by="Date", ascending=False)
        st.dataframe(display.style.format({'Amount': 'Rs. {:,.2f}'}), use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════
# PAGE: GENERATE REPORT
# ═══════════════════════════════════════════════════════════════
elif page == "📄 Generate Report":
    st.markdown("<p class='page-header'>Generate Report</p><p class='page-subheader'>Export a formatted PDF financial summary</p>", unsafe_allow_html=True)

    if df.empty:
        st.warning("No expense data available to generate a report.")
    else:
        this_month = date.today().replace(day=1)
        monthly_df = df[df['Date'] >= this_month]

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("### Report Preview")
            total = df['Amount'].sum()
            monthly = monthly_df['Amount'].sum() if not monthly_df.empty else 0
            top_cat = df.groupby('Category')['Amount'].sum().idxmax()

            st.markdown(f"""
            <div class='glass-card-accent'>
                <p style='font-family: Syne; font-size: 1.1rem; font-weight: 700; color: #c4b5fd; margin: 0 0 1rem;'>
                    ClearSpend AI — Financial Report
                </p>
                <p style='font-family: DM Sans; font-size: 0.82rem; color: #6b6880; margin: 0;'>User: @{st.session_state.username}</p>
                <p style='font-family: DM Sans; font-size: 0.82rem; color: #6b6880; margin: 0;'>Generated: {date.today()}</p>
                <hr style='border-color: rgba(139,92,246,0.2); margin: 1rem 0;'>
                <div style='display: flex; flex-direction: column; gap: 0.5rem;'>
                    <div style='display: flex; justify-content: space-between;'>
                        <span style='font-family: DM Sans; font-size: 0.85rem; color: #9d9bb5;'>Total All-Time Spend</span>
                        <span style='font-family: Syne; font-size: 0.9rem; color: #f0eeff; font-weight: 600;'>Rs. {total:,.2f}</span>
                    </div>
                    <div style='display: flex; justify-content: space-between;'>
                        <span style='font-family: DM Sans; font-size: 0.85rem; color: #9d9bb5;'>This Month's Spend</span>
                        <span style='font-family: Syne; font-size: 0.9rem; color: #f0eeff; font-weight: 600;'>Rs. {monthly:,.2f}</span>
                    </div>
                    <div style='display: flex; justify-content: space-between;'>
                        <span style='font-family: DM Sans; font-size: 0.85rem; color: #9d9bb5;'>Top Category</span>
                        <span style='font-family: Syne; font-size: 0.9rem; color: #f0eeff; font-weight: 600;'>{top_cat}</span>
                    </div>
                    <div style='display: flex; justify-content: space-between;'>
                        <span style='font-family: DM Sans; font-size: 0.85rem; color: #9d9bb5;'>Total Transactions</span>
                        <span style='font-family: Syne; font-size: 0.9rem; color: #f0eeff; font-weight: 600;'>{len(df)}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with c2:
            st.markdown("### Generate")
            st.markdown("""
            <div class='glass-card'>
                <p style='font-family: DM Sans; font-size: 0.85rem; color: #9d9bb5; line-height: 1.7;'>
                    The PDF report includes:
                </p>
                <ul style='font-family: DM Sans; font-size: 0.85rem; color: #6b6880; line-height: 2;'>
                    <li>Complete financial summary</li>
                    <li>Category-wise breakdown</li>
                    <li>Last 30 transactions table</li>
                    <li>Monthly spending stats</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🖨️ Generate PDF Report", use_container_width=True):
                with st.spinner("Generating PDF..."):
                    try:
                        pdf = FPDF()
                        pdf.add_page()
                        pdf.set_fill_color(9, 9, 15)
                        pdf.rect(0, 0, 210, 297, 'F')

                        pdf.set_font("Arial", 'B', 22)
                        pdf.set_text_color(200, 180, 255)
                        pdf.cell(0, 15, "ClearSpend AI", ln=True, align='C')

                        pdf.set_font("Arial", size=11)
                        pdf.set_text_color(150, 140, 180)
                        pdf.cell(0, 8, "Financial Intelligence Report", ln=True, align='C')
                        pdf.cell(0, 8, f"User: @{st.session_state.username}  |  Date: {date.today()}", ln=True, align='C')
                        pdf.ln(8)

                        pdf.set_font("Arial", 'B', 13)
                        pdf.set_text_color(200, 180, 255)
                        pdf.cell(0, 10, "Summary", ln=True)
                        pdf.set_font("Arial", size=11)
                        pdf.set_text_color(220, 215, 240)
                        pdf.cell(0, 8, f"Total All-Time Expenditure: Rs. {df['Amount'].sum():,.2f}", ln=True)
                        pdf.cell(0, 8, f"This Month: Rs. {monthly:,.2f}  |  Transactions: {len(df)}", ln=True)
                        pdf.cell(0, 8, f"Budget Target: Rs. {budget_limit:,.2f}  |  Top Category: {top_cat}", ln=True)
                        pdf.ln(6)

                        pdf.set_font("Arial", 'B', 13)
                        pdf.set_text_color(200, 180, 255)
                        pdf.cell(0, 10, "Category Breakdown", ln=True)
                        cat_totals = df.groupby('Category')['Amount'].sum().sort_values(ascending=False)
                        pdf.set_font("Arial", size=10)
                        for cat, amt in cat_totals.items():
                            pdf.set_text_color(180, 175, 210)
                            pdf.cell(80, 7, f"  {CATEGORY_ICONS.get(cat, '')} {cat}", border=0)
                            pdf.set_text_color(220, 215, 240)
                            pdf.cell(0, 7, f"Rs. {amt:,.2f}", ln=True)
                        pdf.ln(6)

                        pdf.set_font("Arial", 'B', 13)
                        pdf.set_text_color(200, 180, 255)
                        pdf.cell(0, 10, "Recent Transactions (Last 30)", ln=True)
                        pdf.set_font("Arial", 'B', 9)
                        pdf.set_text_color(150, 140, 180)
                        pdf.cell(35, 7, "Date", border=1)
                        pdf.cell(55, 7, "Category", border=1)
                        pdf.cell(35, 7, "Amount", border=1)
                        pdf.cell(65, 7, "Description", border=1)
                        pdf.ln()
                        pdf.set_font("Arial", size=9)
                        pdf.set_text_color(200, 195, 220)
                        for _, row in df.sort_values(by="Date", ascending=False).head(30).iterrows():
                            pdf.cell(35, 6, str(row['Date']), border=1)
                            pdf.cell(55, 6, str(row['Category']), border=1)
                            pdf.cell(35, 6, f"Rs. {row['Amount']:,.2f}", border=1)
                            pdf.cell(65, 6, str(row['Description'])[:28] if pd.notna(row['Description']) else "", border=1)
                            pdf.ln()

                        pdf_bytes = pdf.output(dest='S').encode('latin-1')
                        st.success("✓ PDF generated successfully!")
                        st.download_button(
                            label="📥 Download PDF Report",
                            data=pdf_bytes,
                            file_name=f"{st.session_state.username}_ClearSpend_Report_{date.today()}.pdf",
                            mime='application/pdf',
                            use_container_width=True
                        )
                    except Exception as e:
                        st.error(f"PDF generation error: {e}")
PYEOF
echo "Done"
