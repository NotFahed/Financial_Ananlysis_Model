import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
import hashlib
from datetime import datetime, date, timedelta
import re
from fpdf import FPDF
from PIL import Image
import pytesseract
from sklearn.linear_model import LinearRegression
import numpy as np

# --- 1. Page Configuration ---
st.set_page_config(
    page_title="ClearSpend AI", 
    page_icon="ClearSpend Logo.png", 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# --- 2. Advanced CSS (Retained from Premium Version) ---
st.markdown("""
    <style>
    [data-testid="stHeader"] {background: transparent !important;}
    footer {visibility: hidden;}
    .stApp { background: linear-gradient(135deg, #e0f2fe 0%, #bae6fd 50%, #7dd3fc 100%); background-attachment: fixed; }
    .stMainBlockContainer, .block-container { position: relative !important; z-index: 10 !important; padding-top: 1rem !important; background: transparent !important; }
    div[data-testid="stMarkdownContainer"] p, label { color: #0f172a; }
    h1, h2, h3 { color: #0f172a !important; }

    /* Cards */
    .stForm, .card-container, div[data-testid="metric-container"] {
        background: rgba(255, 255, 255, 0.95) !important; 
        backdrop-filter: blur(15px); border: 1px solid #bae6fd !important;
        border-radius: 16px !important; padding: 25px !important;
        box-shadow: 0 10px 25px rgba(2, 132, 199, 0.1) !important;
    }
    div[data-testid="metric-container"] label { color: #475569 !important; font-weight: 600; }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] { color: #0284c7 !important; font-weight: 800; }

    /* Bulletproof Balance Cards */
    .safe-balance-card {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%) !important; padding: 35px !important;
        border-radius: 20px !important; text-align: center !important; margin-bottom: 25px !important;
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2) !important; border: 1px solid rgba(255,255,255,0.1) !important;
    }
    .safe-balance-card h3 { color: #38bdf8 !important; margin-bottom: 5px !important; font-weight: 600 !important; text-transform: uppercase !important; font-size: 1.1rem !important; }
    .safe-balance-card h1 { color: #ffffff !important; font-size: 4rem !important; margin: 0 !important; font-weight: 900 !important; }
    .danger-balance-card { background: linear-gradient(135deg, #7f1d1d 0%, #dc2626 100%) !important; padding: 35px !important; border-radius: 20px !important; text-align: center !important; margin-bottom: 25px !important; box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2) !important; }
    .danger-balance-card h3 { color: #fca5a5 !important; margin-bottom: 5px !important; font-weight: 600 !important; text-transform: uppercase !important; font-size: 1.1rem !important; }
    .danger-balance-card h1 { color: #ffffff !important; font-size: 4rem !important; margin: 0 !important; font-weight: 900 !important; }

    /* Inputs & Buttons */
    div.stButton > button { background: linear-gradient(90deg, #0284c7 0%, #0ea5e9 100%); border: none; color: #ffffff !important; border-radius: 8px; font-weight: 600; }
    div.stButton > button * { color: #ffffff !important; }
    .stTextInput input, .stNumberInput input, .stSelectbox > div > div { background-color: #ffffff !important; color: #0f172a !important; border: 1px solid #7dd3fc !important; border-radius: 8px; }
    [data-testid="stSidebar"] { background-color: rgba(255, 255, 255, 0.7) !important; backdrop-filter: blur(15px); border-right: 1px solid #bae6fd; }
    </style>
""", unsafe_allow_html=True)

DB_FILE = "expenses.db"
CATEGORIES = ["Food & Dining", "Transport", "Utilities", "Entertainment", "Shopping", "Health", "Other"]

# --- 3. Database Initialization (Upgraded) ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS expenses (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, Date TEXT NOT NULL, Category TEXT NOT NULL, Amount REAL NOT NULL, Description TEXT)''')
    # New Tables for Advanced Features
    c.execute('''CREATE TABLE IF NOT EXISTS subscriptions (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, Title TEXT NOT NULL, Amount REAL NOT NULL, Category TEXT, Last_Logged TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS goals (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, Goal_Name TEXT NOT NULL, Target_Amount REAL NOT NULL, Saved_Amount REAL NOT NULL)''')
    conn.commit()
    conn.close()

init_db()

# --- Utility Functions ---
def hash_password(password): return hashlib.sha256(str.encode(password)).hexdigest()
def get_conn(): return sqlite3.connect(DB_FILE)

# --- 4. Login System ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.username = None

if not st.session_state.authenticated:
    col_left, _, col_right = st.columns([1.2, 0.1, 1.2])
    with col_left:
        st.image("ClearSpend Logo.png", width=350)
        st.markdown("<h1 style='font-size: 3rem; margin-bottom: 0;'>Financial Clarity.</h1><h3 style='color: #0284c7;'>AI-Powered.</h3>", unsafe_allow_html=True)
        st.markdown("<p style='font-size: 1.1rem; color: #334155;'>ClearSpend utilizes machine learning and OCR to automate and predict your capital flow.</p>", unsafe_allow_html=True)
    with col_right:
        with st.container():
            tab1, tab2 = st.tabs(["🔑 Log In", "📝 Register"])
            with tab1:
                with st.form("login_form"):
                    log_user = st.text_input("Username")
                    log_pass = st.text_input("Password", type="password")
                    if st.form_submit_button("SECURE LOGIN", use_container_width=True):
                        conn = get_conn()
                        c = conn.cursor()
                        c.execute('SELECT id, password FROM users WHERE username = ?', (log_user,))
                        data = c.fetchone()
                        conn.close()
                        if data and data[1] == hash_password(log_pass):
                            st.session_state.authenticated, st.session_state.user_id, st.session_state.username = True, data[0], log_user
                            st.rerun()
                        else: st.error("Incorrect credentials.")
            with tab2:
                with st.form("register_form"):
                    reg_user, reg_pass = st.text_input("Choose Username"), st.text_input("Choose Password", type="password")
                    if st.form_submit_button("CREATE ACCOUNT", use_container_width=True):
                        try:
                            conn = get_conn()
                            conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (reg_user, hash_password(reg_pass)))
                            conn.commit()
                            st.success("Account created!")
                        except sqlite3.IntegrityError:
                            st.error("Username exists.")
    st.markdown("<div style='text-align: center; position: fixed; bottom: 10px; width: 100%;'><p style='color: #64748b; font-weight: 600;'>&copy; 2026 Fahad Shahbaz Kamyana. All rights reserved.</p></div>", unsafe_allow_html=True)
    st.stop()

# --- Core Data Loading & Auto-Subscriptions ---
def process_subscriptions():
    conn = get_conn()
    curr_month = datetime.now().strftime("%Y-%m")
    subs = pd.read_sql_query("SELECT * FROM subscriptions WHERE user_id = ?", conn, params=(st.session_state.user_id,))
    for _, sub in subs.iterrows():
        if sub['Last_Logged'] != curr_month:
            conn.execute('INSERT INTO expenses (user_id, Date, Category, Amount, Description) VALUES (?, ?, ?, ?, ?)', 
                         (st.session_state.user_id, date.today().strftime("%Y-%m-%d"), sub['Category'], sub['Amount'], f"Auto-Sub: {sub['Title']}"))
            conn.execute('UPDATE subscriptions SET Last_Logged = ? WHERE id = ?', (curr_month, sub['id']))
    conn.commit()
    conn.close()

process_subscriptions() # Run on load

conn = get_conn()
df = pd.read_sql_query("SELECT * FROM expenses WHERE user_id = ?", conn, params=(st.session_state.user_id,))
conn.close()
if not df.empty: df['Date'] = pd.to_datetime(df['Date']).dt.date

# --- Sidebar ---
st.sidebar.image("ClearSpend Logo.png", width=180)
st.sidebar.markdown(f"<h3 style='color: #0284c7 !important;'>Welcome, {st.session_state.username}</h3>", unsafe_allow_html=True)
page = st.sidebar.radio("Navigation", ["📊 AI Dashboard", "📸 Smart Log Expense", "🎯 Goals & Subs", "📜 Master Ledger", "📄 Generate Report"])
budget_limit = st.sidebar.number_input("Monthly Target (Rs.)", min_value=1000.0, value=25000.0, step=1000.0)
if st.sidebar.button("🚪 Logout"): st.session_state.authenticated = False; st.rerun()

# --- Page 1: AI Dashboard ---
if page == "📊 AI Dashboard":
    this_month = date.today().replace(day=1)
    monthly_spend = df[df['Date'] >= this_month]['Amount'].sum() if not df.empty else 0
    rem_bal = budget_limit - monthly_spend
    
    if rem_bal >= 0:
        st.markdown(f"<div class='safe-balance-card'><h3>Available Balance</h3><h1>Rs. {rem_bal:,.2f}</h1></div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='danger-balance-card'><h3>Overbudget!</h3><h1>Rs. {abs(rem_bal):,.2f}</h1></div>", unsafe_allow_html=True)
    
    if not df.empty:
        # AI Predictive Budgeting Model
        daily_totals = df.groupby('Date')['Amount'].sum().reset_index()
        daily_totals['DaysFromStart'] = (pd.to_datetime(daily_totals['Date']) - pd.to_datetime(daily_totals['Date']).min()).dt.days
        
        if len(daily_totals) > 2:
            model = LinearRegression()
            model.fit(daily_totals[['DaysFromStart']], daily_totals['Amount'])
            next_days = np.array([[daily_totals['DaysFromStart'].max() + i] for i in range(1, 8)])
            predictions = model.predict(next_days)
            pred_spend = sum([p for p in predictions if p > 0])
        else:
            pred_spend = 0
            
        c1, c2, c3 = st.columns(3)
        c1.metric("Spent This Month", f"Rs. {monthly_spend:,.2f}")
        c2.metric("AI Predicted Next 7 Days", f"Rs. {pred_spend:,.2f}")
        c3.metric("Total Logged Entries", len(df))
        
        chart_col1, chart_col2 = st.columns(2)
        with chart_col1:
            fig_pie = px.pie(df[df['Date'] >= this_month], values='Amount', names='Category', hole=0.6, template="plotly_white", title="Monthly Breakdown")
            st.plotly_chart(fig_pie, use_container_width=True)
        with chart_col2:
            fig_bar = px.bar(daily_totals.tail(14), x='Date', y='Amount', template="plotly_white", title="Recent Daily Trends", color_discrete_sequence=['#0ea5e9'])
            st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("Log expenses to activate AI algorithms.")

# --- Page 2: Smart Log Expense (OCR & NLP) ---
elif page == "📸 Smart Log Expense":
    st.markdown("<h1>Smart Transaction Logger</h1>", unsafe_allow_html=True)
    
    # Simple NLP Keyword Categorizer
    def auto_categorize(desc):
        desc = desc.lower()
        if any(word in desc for word in ['uber', 'bus', 'fuel', 'petrol', 'train']): return "Transport"
        if any(word in desc for word in ['pizza', 'lunch', 'dinner', 'kfc', 'cafe']): return "Food & Dining"
        if any(word in desc for word in ['electric', 'bill', 'wifi', 'gas']): return "Utilities"
        if any(word in desc for word in ['movie', 'game', 'netflix']): return "Entertainment"
        return "Other"

    t1, t2 = st.tabs(["✍️ Manual / NLP Entry", "📸 OCR Receipt Scanner"])
    
    with t1:
        with st.form("manual_form"):
            desc = st.text_input("Description (AI will guess category)", placeholder="e.g. KFC lunch")
            auto_cat = auto_categorize(desc) if desc else CATEGORIES[0]
            category = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(auto_cat) if auto_cat in CATEGORIES else 0)
            amount = st.number_input("Amount", min_value=0.0, step=100.0)
            if st.form_submit_button("SAVE"):
                conn = get_conn()
                conn.execute('INSERT INTO expenses (user_id, Date, Category, Amount, Description) VALUES (?, ?, ?, ?, ?)', (st.session_state.user_id, date.today(), category, amount, desc))
                conn.commit(); conn.close()
                st.success("Saved successfully.")
                
    with t2:
        st.markdown("Upload a receipt and AI will extract the total amount.")
        uploaded_file = st.file_uploader("Choose a receipt image", type=['png', 'jpg', 'jpeg'])
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, width=300)
            if st.button("Scan with OCR Engine"):
                with st.spinner("Extracting text via Tesseract..."):
                    try:
                        extracted_text = pytesseract.image_to_string(image)
                        # Regex to find amounts (e.g., Total: 1500)
                        amounts = re.findall(r'\d+\.\d{2}|\b\d{2,5}\b', extracted_text)
                        if amounts:
                            max_amt = max([float(a) for a in amounts])
                            st.success(f"Detected Total: Rs. {max_amt}")
                            st.info("Please use the manual entry tab to save this extracted amount.")
                        else:
                            st.warning("Could not clearly detect an amount.")
                    except Exception as e:
                        st.error("OCR Engine Error. Ensure packages.txt contains tesseract-ocr.")

# --- Page 3: Goals & Subscriptions ---
elif page == "🎯 Goals & Subs":
    st.markdown("<h1>Automation & Savings</h1>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Recurring Subscriptions")
        with st.form("sub_form"):
            s_title = st.text_input("Service Name (e.g. Gym, Netflix)")
            s_amt = st.number_input("Monthly Cost", min_value=0.0)
            s_cat = st.selectbox("Category", CATEGORIES)
            if st.form_submit_button("Add Subscription"):
                conn = get_conn()
                conn.execute('INSERT INTO subscriptions (user_id, Title, Amount, Category, Last_Logged) VALUES (?, ?, ?, ?, ?)', (st.session_state.user_id, s_title, s_amt, s_cat, "Never"))
                conn.commit(); conn.close()
                st.success("Added! This will auto-log every month.")
        
        # Display Subs
        conn = get_conn()
        subs = pd.read_sql_query("SELECT Title, Amount FROM subscriptions WHERE user_id = ?", conn, params=(st.session_state.user_id,))
        if not subs.empty: st.dataframe(subs, hide_index=True)
        conn.close()

    with c2:
        st.subheader("Savings Goals")
        with st.form("goal_form"):
            g_title = st.text_input("Goal Name (e.g. New Laptop)")
            g_target = st.number_input("Target Amount", min_value=0.0)
            if st.form_submit_button("Create Goal"):
                conn = get_conn()
                conn.execute('INSERT INTO goals (user_id, Goal_Name, Target_Amount, Saved_Amount) VALUES (?, ?, ?, 0)', (st.session_state.user_id, g_title, g_target))
                conn.commit(); conn.close()
                st.success("Goal Created!")
                
        # Update and Display Goals
        conn = get_conn()
        goals = pd.read_sql_query("SELECT id, Goal_Name, Target_Amount, Saved_Amount FROM goals WHERE user_id = ?", conn, params=(st.session_state.user_id,))
        for _, g in goals.iterrows():
            st.write(f"**{g['Goal_Name']}**")
            st.progress(min(g['Saved_Amount'] / g['Target_Amount'], 1.0))
            st.write(f"Saved: {g['Saved_Amount']} / {g['Target_Amount']}")
            if st.button(f"Add Rs. 1000 to {g['Goal_Name']}", key=g['id']):
                conn.execute('UPDATE goals SET Saved_Amount = Saved_Amount + 1000 WHERE id = ?', (g['id'],))
                conn.commit(); st.rerun()
        conn.close()

# --- Page 4: Master Ledger ---
elif page == "📜 Master Ledger":
    st.markdown("<h1>Complete Financial Ledger</h1>", unsafe_allow_html=True)
    if not df.empty:
        st.dataframe(df[['Date', 'Category', 'Amount', 'Description']].sort_values(by="Date", ascending=False), use_container_width=True, hide_index=True)
    else: st.info("Ledger empty.")

# --- Page 5: Generate Report (PDF) ---
elif page == "📄 Generate Report":
    st.markdown("<h1>Export Official Documents</h1>", unsafe_allow_html=True)
    st.markdown("Generate a formatted PDF document containing your complete financial summary.")
    
    if st.button("Generate Monthly PDF Report"):
        if not df.empty:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", 'B', 16)
            pdf.cell(200, 10, txt="ClearSpend AI - Financial Report", ln=True, align='C')
            pdf.set_font("Arial", size=12)
            pdf.cell(200, 10, txt=f"User: {st.session_state.username} | Date: {date.today()}", ln=True, align='C')
            pdf.ln(10)
            
            total_spend = df['Amount'].sum()
            pdf.cell(200, 10, txt=f"Total Expenditures: Rs. {total_spend:,.2f}", ln=True)
            pdf.ln(5)
            
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(40, 10, "Date", border=1); pdf.cell(50, 10, "Category", border=1); pdf.cell(40, 10, "Amount", border=1); pdf.cell(60, 10, "Note", border=1)
            pdf.ln()
            
            pdf.set_font("Arial", size=10)
            for _, row in df.tail(20).iterrows():
                pdf.cell(40, 10, str(row['Date']), border=1); pdf.cell(50, 10, str(row['Category']), border=1)
                pdf.cell(40, 10, str(row['Amount']), border=1); pdf.cell(60, 10, str(row['Description'])[:20], border=1)
                pdf.ln()
                
            pdf_bytes = pdf.output(dest='S').encode('latin-1')
            st.success("PDF Generated Successfully!")
            st.download_button(label="📥 Download PDF", data=pdf_bytes, file_name=f"{st.session_state.username}_Report.pdf", mime='application/pdf')
        else:
            st.warning("Not enough data to generate a report.")
