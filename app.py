# app.py
# Premium Smart Expense Tracker GUI
# Run: streamlit run app.py

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime


# PAGE CONFIG
st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

FILE_NAME = "expenses_data.csv"


# MODERN CSS UI
st.markdown("""
<style>

html, body, [class*="css"]{
    font-family: 'Segoe UI', sans-serif;
}

/* background */
.stApp{
    background: linear-gradient(to right, #eef2f3, #dfe9f3);
}

/* top heading */
.main-title{
    font-size:42px;
    font-weight:700;
    color:#0f172a;
}

.sub-text{
    color:#475569;
    font-size:17px;
    margin-bottom:20px;
}

/* cards */
.card{
    background:white;
    padding:22px;
    border-radius:18px;
    box-shadow:0 8px 20px rgba(0,0,0,0.08);
    margin-bottom:18px;
}

/* sidebar */
section[data-testid="stSidebar"]{
    background: #0f172a;
}

section[data-testid="stSidebar"] *{
    color:white;
}

/* button */
.stButton>button{
    background: linear-gradient(90deg,#2563eb,#1d4ed8);
    color:white;
    border:none;
    border-radius:12px;
    height:45px;
    width:100%;
    font-size:16px;
    font-weight:600;
}

.stButton>button:hover{
    background: linear-gradient(90deg,#1d4ed8,#1e40af);
}

/* metric cards */
[data-testid="metric-container"]{
    background:white;
    border-radius:16px;
    padding:18px;
    box-shadow:0 6px 15px rgba(0,0,0,0.06);
}

</style>
""", unsafe_allow_html=True)

# DATA FUNCTIONS

def create_file():
    if not os.path.exists(FILE_NAME):
        df = pd.DataFrame(columns=[
            "Date", "Category", "Amount", "Description"
        ])
        df.to_csv(FILE_NAME, index=False)

def load_data():
    create_file()
    return pd.read_csv(FILE_NAME)

def save_data(df):
    df.to_csv(FILE_NAME, index=False)

def add_expense(date, category, amount, description):
    df = load_data()

    new_row = pd.DataFrame([{
        "Date": date.strftime("%d-%m-%Y"),
        "Category": category,
        "Amount": amount,
        "Description": description
    }])

    df = pd.concat([df, new_row], ignore_index=True)
    save_data(df)


# HEADER

st.markdown('<div class="main-title">💰 Smart Expense Tracker</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-text">Track daily expenses with beautiful reports & smart insights.</div>', unsafe_allow_html=True)


# SIDEBAR

menu = st.sidebar.radio(
    "Navigation",
    [
        "🏠 Dashboard",
        "➕ Add Expense",
        "📊 Reports",
        "📋 Records"
    ]
)


# DASHBOARD

if menu == "🏠 Dashboard":

    df = load_data()

    if len(df) == 0:
        st.info("No expenses added yet.")
    else:
        total = df["Amount"].sum()
        avg = df["Amount"].mean()
        top = df.groupby("Category")["Amount"].sum().idxmax()

        a, b, c = st.columns(3)

        a.metric("💸 Total Spending", f"₹{total:.2f}")
        b.metric("📈 Average Expense", f"₹{avg:.2f}")
        c.metric("🔥 Highest Category", top)

        st.markdown("### Recent Transactions")
        st.dataframe(df.tail(10), use_container_width=True)

# ADD EXPENSE

elif menu == "➕ Add Expense":

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("Add New Expense")

    c1, c2 = st.columns(2)

    with c1:
        date = st.date_input("Date", datetime.today())

    with c2:
        category = st.selectbox(
            "Category",
            ["Food", "Travel", "Bills", "Shopping", "Health", "Entertainment", "Other"]
        )

    amount = st.number_input(
        "Amount",
        min_value=1.0,
        step=1.0
    )

    description = st.text_input("Description")

    if st.button("Save Expense"):
        add_expense(date, category, amount, description)
        st.success("Expense Added Successfully!")

    st.markdown('</div>', unsafe_allow_html=True)

# REPORTS
elif menu == "📊 Reports":

    df = load_data()

    if len(df) == 0:
        st.warning("No expense data found.")
    else:
        st.subheader("Expense Analysis")

        summary = df.groupby("Category")["Amount"].sum()

        left, right = st.columns(2)

        # Pie Chart
        with left:
            st.markdown('<div class="card">', unsafe_allow_html=True)

            fig1, ax1 = plt.subplots()
            ax1.pie(
                summary.values,
                labels=summary.index,
                autopct="%1.1f%%",
                startangle=90
            )
            ax1.axis("equal")
            st.pyplot(fig1)

            st.markdown('</div>', unsafe_allow_html=True)

        # Bar Chart
        with right:
            st.markdown('<div class="card">', unsafe_allow_html=True)

            fig2, ax2 = plt.subplots()
            ax2.bar(summary.index, summary.values)
            plt.xticks(rotation=35)
            plt.title("Category Spending")
            st.pyplot(fig2)

            st.markdown('</div>', unsafe_allow_html=True)

        # Highest Spending Category
        top_category = summary.idxmax()
        top_amount = summary.max()

        st.success(
            f"Highest Spending Category: {top_category} (₹{top_amount:.2f})"
        )

        # Suggestions
        st.markdown("### 💡 Suggestions")

        if top_category == "Food":
            st.info("Try reducing restaurant expenses and cook more meals at home.")
        elif top_category == "Travel":
            st.info("Use public transport or plan grouped travel.")
        elif top_category == "Bills":
            st.info("Monitor electricity/mobile usage to reduce bills.")
        elif top_category == "Shopping":
            st.info("Avoid impulse buying. Purchase only planned items.")
        else:
            st.info("Set category budgets to improve savings.")

# RECORDS
elif menu == "📋 Records":

    df = load_data()

    st.subheader("All Expense Records")

    if len(df) == 0:
        st.warning("No records available.")
    else:
        st.dataframe(df, use_container_width=True)

        if st.button("Delete All Records"):
            os.remove(FILE_NAME)
            st.success("All data deleted successfully.")