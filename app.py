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

# --- 2. Advanced Sky Blue CSS & Bulletproof Elements ---
st.markdown("""
    <style>
    [data-testid="stHeader"] {background: transparent !important;}
    footer {visibility: hidden;}
    
    .stApp {
        background: linear-gradient(135deg, #e0f2fe 0%, #bae6fd 50%, #7dd3fc 100%);
        background-attachment: fixed;
    }

    .stMainBlockContainer, .block-container {
        position: relative !important; z-index: 10 !important;
        padding-top: 1rem !important; background: transparent !important;
    }

    /* Fixed Global Text Colors */
    div[data-testid="stMarkdownContainer"] p, label { color: #0f172a; }
    h1, h2, h3 { color: #0f172a !important; }

    /* Glass Cards */
    .stForm, .card-container {
        background: rgba(255, 255, 255, 0.85) !important; backdrop-filter: blur(15px);
        border: 1px solid rgba(255,255,255, 0.8) !important; border-radius: 16px !important;
        padding: 30px !important; box-shadow: 0 15px 35px rgba(2, 132, 199, 0.15) !important;
    }

    /* Clean Metric Cards */
    div[data-testid="metric-container"] {
        background: rgba(255, 255, 255, 0.95) !important; border: 1px solid #bae6fd !important;
        padding: 20px; border-radius: 12px; box-shadow: 0 4px 12px rgba(2, 132, 199, 0.08);
    }
    div[data-testid="metric-container"] label { color: #475569 !important; font-weight: 600; }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] { color: #0284c7 !important; font-weight: 800; }

    /* Gradient Buttons */
    div.stButton > button {
        background: linear-gradient(90deg, #0284c7 0%, #0ea5e9 100%); border: none;
        color: #ffffff !important; border-radius: 8px; font-weight: 600; padding: 12px 20px;
        box-shadow: 0 4px 15px rgba(2, 132, 199, 0.4); transition: all 0.3s ease;
    }
    div.stButton > button * { color: #ffffff !important; }
    div.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 8px 25px rgba(2, 132, 199, 0.5); }

    /* Inputs */
    .stTextInput input, .stNumberInput input, .stSelectbox > div > div {
        background-color: #ffffff !important; color: #0f172a !important;
        border: 1px solid #7dd3fc !important; border-radius: 8px;
    }
    
    [data-testid="stSidebar"] {
        background-color: rgba(255, 255, 255, 0.7) !important; backdrop-filter: blur(15px); border-right: 1px solid #bae6fd;
    }
    </style>
""", unsafe_allow_html=True)

DB_FILE = "expenses.db"
CATEGORIES = ["Food & Dining", "Transport", "Utilities", "Entertainment", "Shopping", "Health", "Other"]

# --- 3. Complete Database Initialization ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Users & Main Expenses
    c.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS expenses (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, Date TEXT NOT NULL, Category TEXT NOT NULL, Amount REAL NOT NULL, Description TEXT)''')
    # AI Goals & Subs
    c.execute('''CREATE TABLE IF NOT EXISTS subscriptions (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, Title TEXT NOT NULL, Amount REAL NOT NULL, Category TEXT, Last_Logged TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS goals (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, Goal_Name TEXT NOT NULL, Target_Amount REAL NOT NULL, Saved_Amount REAL NOT NULL)''')
    # Shared Expenses (Splits)
    c.execute('''CREATE TABLE IF NOT EXISTS splits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, Date TEXT NOT NULL, Description TEXT NOT NULL,
                    Total_Bill REAL NOT NULL, People INTEGER NOT NULL, My_Share REAL NOT NULL, To_Collect REAL NOT NULL, Collected REAL DEFAULT 0)''')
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
        st.markdown("<p style='font-size: 1.1rem; color: #334155;'>ClearSpend is a personal finance app that helps you efficiently track daily expenses, manage your monthly budget, and visualize your spending habits.</p>", unsafe_allow_html=True)
    with col_right:
        with st.container():
            st.markdown("<h3 style='text-align: center; color: #0f172a;'>Portal Access</h3>", unsafe_allow_html=True)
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
                            st.success("Account created successfully! You may now log in.")
                        except sqlite3.IntegrityError:
                            st.error("Username already exists.")
                            
    st.markdown("<br><br><br><br>", unsafe_allow_html=True)
    st.markdown("<div style='text-align: center; width: 100%;'><p style='color: #64748b; font-weight: 600; font-size: 0.95rem;'>&copy; 2026 Fahad Shahbaz Kamyana. All rights reserved.</p></div>", unsafe_allow_html=True)
    st.stop()

# --- Process Auto-Subscriptions on Load ---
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

process_subscriptions() 

# --- Core Data Loading ---
conn = get_conn()
df = pd.read_sql_query("SELECT * FROM expenses WHERE user_id = ?", conn, params=(st.session_state.user_id,))
conn.close()
if not df.empty: df['Date'] = pd.to_datetime(df['Date']).dt.date

# --- Sidebar ---
st.sidebar.image("ClearSpend Logo.png", width=180)
st.sidebar.markdown(f"<h3 style='color: #0284c7 !important;'>Welcome, {st.session_state.username}</h3>", unsafe_allow_html=True)
st.sidebar.markdown("---")
page = st.sidebar.radio("Navigation", ["📊 AI Dashboard", "📸 Smart Log Expense", "🤝 Shared Expenses", "🎯 Goals & Subs", "📜 Master Ledger", "📄 Generate Report"])
st.sidebar.markdown("---")
budget_limit = st.sidebar.number_input("Monthly Target (Rs.)", min_value=1000.0, value=25000.0, step=1000.0)
st.sidebar.markdown("<br>", unsafe_allow_html=True)
if st.sidebar.button("🚪 Secure Logout", use_container_width=True): 
    st.session_state.authenticated = False; st.rerun()

# --- Page 1: AI Dashboard ---
if page == "📊 AI Dashboard":
    this_month = date.today().replace(day=1)
    monthly_spend = df[df['Date'] >= this_month]['Amount'].sum() if not df.empty else 0
    rem_bal = budget_limit - monthly_spend
    
    if rem_bal >= 0:
        st.markdown(f"""
            <div style='background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); padding: 35px; border-radius: 20px; text-align: center; box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2); border: 1px solid rgba(255,255,255,0.1); margin-bottom: 25px;'>
                <div style='color: #ffffff; margin-bottom: 5px; font-weight: 600; text-transform: uppercase; font-size: 1.1rem; letter-spacing: 1px;'>Available Balance This Month</div>
                <div style='color: #ffffff; font-size: 4rem; margin: 0; font-weight: 900; text-shadow: 0 2px 10px rgba(0,0,0,0.3);'>Rs. {rem_bal:,.2f}</div>
            </div>
        """, unsafe_allow_html=True)
    else:
         st.markdown(f"""
            <div style='background: linear-gradient(135deg, #7f1d1d 0%, #dc2626 100%); padding: 35px; border-radius: 20px; text-align: center; box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2); border: 1px solid rgba(255,255,255,0.1); margin-bottom: 25px;'>
                <div style='color: #ffffff; margin-bottom: 5px; font-weight: 600; text-transform: uppercase; font-size: 1.1rem; letter-spacing: 1px;'>Overbudget Warning!</div>
                <div style='color: #ffffff; font-size: 4rem; margin: 0; font-weight: 900; text-shadow: 0 2px 10px rgba(0,0,0,0.3);'>Rs. {abs(rem_bal):,.2f} (Over)</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<h3 style='color: #0f172a !important;'>📈 AI Intelligence & Statistics</h3>", unsafe_allow_html=True)
    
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
        
        chart_col1, chart_col2 = st.columns([1.2, 1])
        with chart_col1:
            fig_pie = px.pie(df[df['Date'] >= this_month], values='Amount', names='Category', hole=0.6, template="plotly_white", title="Expenditure Breakdown")
            fig_pie.update_layout(margin=dict(t=40, b=10, l=10, r=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_pie, use_container_width=True)
        with chart_col2:
            st.markdown("**Recent Transactions**")
            recent_df = df.sort_values(by="Date", ascending=False).head(5)
            st.dataframe(recent_df[['Date', 'Category', 'Amount']], use_container_width=True, hide_index=True)
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("**Budget Usage**")
            budget_percentage = min(monthly_spend / budget_limit, 1.0)
            st.progress(budget_percentage)
            st.write(f"Used {budget_percentage*100:.1f}% of Rs. {budget_limit:,.2f}")
    else:
        st.info("Log expenses to activate AI algorithms.")

# --- Page 2: Smart Log Expense (OCR & NLP) ---
elif page == "📸 Smart Log Expense":
    st.markdown("<h1 style='color: #0f172a !important;'>Smart Transaction Logger</h1>", unsafe_allow_html=True)
    
    # NLP Keyword Categorizer
    def auto_categorize(desc):
        desc = desc.lower()
        if any(word in desc for word in ['uber', 'bus', 'fuel', 'petrol', 'train', 'flight', 'fare']): return "Transport"
        if any(word in desc for word in ['pizza', 'lunch', 'dinner', 'kfc', 'cafe', 'restaurant', 'food']): return "Food & Dining"
        if any(word in desc for word in ['electric', 'bill', 'wifi', 'gas', 'water', 'rent']): return "Utilities"
        if any(word in desc for word in ['movie', 'game', 'netflix', 'cinema', 'concert']): return "Entertainment"
        if any(word in desc for word in ['mall', 'shirt', 'shoes', 'grocery', 'supermarket']): return "Shopping"
        if any(word in desc for word in ['doctor', 'medicine', 'pharmacy', 'hospital', 'clinic']): return "Health"
        return "Other"

    t1, t2 = st.tabs(["✍️ Manual / AI Entry", "📸 OCR Receipt Scanner"])
    
    with t1:
        with st.form("manual_form", clear_on_submit=True):
            exp_date = st.date_input("Date", date.today())
            desc = st.text_input("Description (AI will auto-select category)", placeholder="e.g. Uber ride to office")
            auto_cat = auto_categorize(desc) if desc else CATEGORIES[0]
            category = st.selectbox("Category", CATEGORIES, index=CATEGORIES.index(auto_cat) if auto_cat in CATEGORIES else 0)
            amount = st.number_input("Amount (Rs.)", min_value=0.0, format="%.2f", step=100.0)
            st.markdown("<br>", unsafe_allow_html=True)
            if st.form_submit_button("SAVE TRANSACTION", use_container_width=True):
                if amount > 0:
                    conn = get_conn()
                    conn.execute('INSERT INTO expenses (user_id, Date, Category, Amount, Description) VALUES (?, ?, ?, ?, ?)', (st.session_state.user_id, str(exp_date), category, amount, desc))
                    conn.commit(); conn.close()
                    st.success(f"Successfully recorded Rs. {amount:,.2f} for {category}.")
                else: st.error("Amount must be greater than zero.")
                
    with t2:
        st.markdown("Upload a receipt and our Computer Vision model will extract the total amount.")
        uploaded_file = st.file_uploader("Choose a receipt image", type=['png', 'jpg', 'jpeg'])
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.image(image, width=300)
            if st.button("Scan with OCR Engine", use_container_width=True):
                with st.spinner("Extracting text via Tesseract OCR..."):
                    try:
                        extracted_text = pytesseract.image_to_string(image)
                        amounts = re.findall(r'\d+\.\d{2}|\b\d{2,5}\b', extracted_text)
                        if amounts:
                            max_amt = max([float(a) for a in amounts])
                            st.success(f"Detected Total: Rs. {max_amt}")
                            st.info("Please verify the amount and use the 'Manual / AI Entry' tab to officially log it.")
                        else:
                            st.warning("Could not clearly detect an amount. Ensure the image is clear.")
                    except Exception as e:
                        st.error("OCR Engine Error. Ensure server packages are correctly installed.")

# --- Page 3: Shared Expenses (Professional Bill Splitting) ---
elif page == "🤝 Shared Expenses":
    st.markdown("<h1 style='color: #0f172a !important;'>Shared Expenses & Receivables</h1>", unsafe_allow_html=True)
    st.markdown("Easily split bills with colleagues, friends, or family. Your personal share is automatically logged into your expenses, while the remaining amount is tracked as a pending receivable.")
    
    col1, col2 = st.columns([1.2, 1])
    
    with col1:
        st.markdown("### 📝 Log a Shared Bill")
        with st.form("split_form", clear_on_submit=True):
            s_date = st.date_input("Date", date.today())
            s_desc = st.text_input("Expense Description", placeholder="e.g. Corporate Lunch, Taxi Fare")
            s_cat = st.selectbox("Category (For your personal share)", CATEGORIES)
            s_total = st.number_input("Total Amount Paid by You (Rs.)", min_value=0.0, step=100.0)
            s_people = st.number_input("Total Number of People (Including You)", min_value=2, value=2, step=1)
            
            st.markdown("<br>", unsafe_allow_html=True)
            if st.form_submit_button("Calculate & Split", use_container_width=True):
                if s_total > 0 and s_people > 1:
                    my_share = s_total / s_people
                    to_collect = s_total - my_share
                    
                    conn = get_conn()
                    c = conn.cursor()
                    # Add personal share to expenses
                    c.execute('INSERT INTO expenses (user_id, Date, Category, Amount, Description) VALUES (?, ?, ?, ?, ?)', 
                              (st.session_state.user_id, str(s_date), s_cat, my_share, f"{s_desc} (My Share of Rs.{s_total})"))
                    # Add the rest to pending splits
                    c.execute('INSERT INTO splits (user_id, Date, Description, Total_Bill, People, My_Share, To_Collect, Collected) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                              (st.session_state.user_id, str(s_date), s_desc, s_total, s_people, my_share, to_collect, 0))
                    conn.commit()
                    conn.close()
                    
                    st.success(f"Expense Split! Your share (Rs. {my_share:,.2f}) added to expenses. Rs. {to_collect:,.2f} added to pending receivables.")
                else:
                    st.error("Invalid total amount or people count.")

    with col2:
        st.markdown("### 💰 Pending Collections")
        conn = get_conn()
        splits_df = pd.read_sql_query("SELECT * FROM splits WHERE user_id = ? AND Collected < To_Collect", conn, params=(st.session_state.user_id,))
        
        if splits_df.empty:
            st.info("Excellent! You have no outstanding receivables.")
        else:
            total_pending = (splits_df['To_Collect'] - splits_df['Collected']).sum()
            st.metric("Outstanding Receivables", f"Rs. {total_pending:,.2f}")
            st.markdown("---")
            
            for _, row in splits_df.iterrows():
                remaining = row['To_Collect'] - row['Collected']
                with st.expander(f"📌 {row['Description']} - Pending: Rs. {remaining:,.2f}", expanded=False):
                    st.write(f"**Date:** {row['Date']} | **Total Bill:** Rs. {row['Total_Bill']}")
                    st.write(f"**Split Among:** {row['People']} People | **Per Head:** Rs. {row['My_Share']}")
                    
                    with st.form(f"collect_form_{row['id']}"):
                        amt_received = st.number_input("Amount Received (Rs.)", min_value=0.0, max_value=float(remaining), value=float(remaining))
                        if st.form_submit_button("Mark as Received", use_container_width=True):
                            c = conn.cursor()
                            c.execute("UPDATE splits SET Collected = Collected + ? WHERE id = ?", (amt_received, row['id']))
                            conn.commit()
                            st.success(f"Successfully recorded receipt of Rs. {amt_received:,.2f}")
                            st.rerun()
        conn.close()

# --- Page 4: Goals & Subscriptions ---
elif page == "🎯 Goals & Subs":
    st.markdown("<h1 style='color: #0f172a !important;'>Financial Automation & Planning</h1>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Recurring Subscriptions")
        with st.form("sub_form", clear_on_submit=True):
            s_title = st.text_input("Service Name", placeholder="e.g. Gym Membership, Netflix")
            s_amt = st.number_input("Monthly Cost (Rs.)", min_value=0.0, step=100.0)
            s_cat = st.selectbox("Category", CATEGORIES)
            st.markdown("<br>", unsafe_allow_html=True)
            if st.form_submit_button("Add Subscription", use_container_width=True):
                conn = get_conn()
                conn.execute('INSERT INTO subscriptions (user_id, Title, Amount, Category, Last_Logged) VALUES (?, ?, ?, ?, ?)', (st.session_state.user_id, s_title, s_amt, s_cat, "Never"))
                conn.commit(); conn.close()
                st.success("Subscription active. It will auto-log every month.")
        
        conn = get_conn()
        subs = pd.read_sql_query("SELECT Title, Amount FROM subscriptions WHERE user_id = ?", conn, params=(st.session_state.user_id,))
        if not subs.empty: st.dataframe(subs, hide_index=True, use_container_width=True)
        conn.close()

    with c2:
        st.subheader("Savings Goals")
        with st.form("goal_form", clear_on_submit=True):
            g_title = st.text_input("Goal Objective", placeholder="e.g. Vacation Fund, New Laptop")
            g_target = st.number_input("Target Amount (Rs.)", min_value=0.0, step=1000.0)
            st.markdown("<br>", unsafe_allow_html=True)
            if st.form_submit_button("Create Goal", use_container_width=True):
                conn = get_conn()
                conn.execute('INSERT INTO goals (user_id, Goal_Name, Target_Amount, Saved_Amount) VALUES (?, ?, ?, 0)', (st.session_state.user_id, g_title, g_target))
                conn.commit(); conn.close()
                st.success("New financial goal established.")
                
        conn = get_conn()
        goals = pd.read_sql_query("SELECT id, Goal_Name, Target_Amount, Saved_Amount FROM goals WHERE user_id = ?", conn, params=(st.session_state.user_id,))
        for _, g in goals.iterrows():
            st.write(f"**{g['Goal_Name']}**")
            st.progress(min(g['Saved_Amount'] / g['Target_Amount'], 1.0))
            st.write(f"Saved: Rs. {g['Saved_Amount']:,.2f} / Rs. {g['Target_Amount']:,.2f}")
            if st.button(f"Deposit Rs. 1000 to {g['Goal_Name']}", key=g['id'], use_container_width=True):
                conn.execute('UPDATE goals SET Saved_Amount = Saved_Amount + 1000 WHERE id = ?', (g['id'],))
                conn.commit(); st.rerun()
        conn.close()

# --- Page 5: Master Ledger ---
elif page == "📜 Master Ledger":
    st.markdown("<h1 style='color: #0f172a !important;'>Complete Financial Ledger</h1>", unsafe_allow_html=True)
    if df.empty:
        st.info("Your ledger is currently empty.")
    else:
        st.download_button("📥 Export Data (CSV)", data=df.to_csv(index=False).encode('utf-8'), file_name=f'{st.session_state.username}_expenses.csv', mime='text/csv')
        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1: search_term = st.text_input("🔍 Search ledger notes...")
        with col2: cat_filter = st.multiselect("📂 Filter by categories", CATEGORIES, default=CATEGORIES)
            
        filtered_df = df.copy()
        if search_term: filtered_df = filtered_df[filtered_df['Description'].str.contains(search_term, case=False, na=False)]
        if cat_filter: filtered_df = filtered_df[filtered_df['Category'].isin(cat_filter)]
            
        st.dataframe(filtered_df[['id', 'Date', 'Category', 'Amount', 'Description']].sort_values(by="Date", ascending=False).style.format({'Amount': '{:,.2f}'}), use_container_width=True, hide_index=True)

# --- Page 6: Generate Report (PDF) ---
elif page == "📄 Generate Report":
    st.markdown("<h1 style='color: #0f172a !important;'>Export Official Documents</h1>", unsafe_allow_html=True)
    st.markdown("Generate a formatted PDF document containing your complete financial summary.")
    
    if st.button("Generate Monthly PDF Report", use_container_width=True):
        if not df.empty:
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", 'B', 16)
            pdf.cell(200, 10, txt="ClearSpend AI - Financial Report", ln=True, align='C')
            pdf.set_font("Arial", size=12)
            pdf.cell(200, 10, txt=f"User: {st.session_state.username} | Date Generated: {date.today()}", ln=True, align='C')
            pdf.ln(10)
            
            total_spend = df['Amount'].sum()
            pdf.cell(200, 10, txt=f"Total Expenditures: Rs. {total_spend:,.2f}", ln=True)
            pdf.ln(5)
            
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(40, 10, "Date", border=1); pdf.cell(50, 10, "Category", border=1); pdf.cell(40, 10, "Amount", border=1); pdf.cell(60, 10, "Note", border=1)
            pdf.ln()
            
            pdf.set_font("Arial", size=10)
            for _, row in df.tail(30).iterrows():
                pdf.cell(40, 10, str(row['Date']), border=1); pdf.cell(50, 10, str(row['Category']), border=1)
                pdf.cell(40, 10, str(row['Amount']), border=1); pdf.cell(60, 10, str(row['Description'])[:25], border=1)
                pdf.ln()
                
            pdf_bytes = pdf.output(dest='S').encode('latin-1')
            st.success("PDF Generated Successfully!")
            st.download_button(label="📥 Download Official PDF", data=pdf_bytes, file_name=f"{st.session_state.username}_Financial_Report.pdf", mime='application/pdf')
        else:
            st.warning("Insufficient data available to generate a comprehensive report.")
