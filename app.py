import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date

st.set_page_config(page_title="Smart Expense Tracker", layout="wide")

DATA_FILE = "expenses.csv"

def load_data():
    try:
        return pd.read_csv(DATA_FILE)
    except FileNotFoundError:
        return pd.DataFrame(columns=["Date", "Category", "Amount", "Description"])

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

if "page" not in st.session_state:
    st.session_state.page = "Home"

df = load_data()
page = st.session_state.page

if page == "Home":
    st.title("💡 Smart Expense Tracker")

    st.markdown("""
    A smart financial management platform to track, analyze,
    and improve your spending habits.
    """)

    st.markdown("### Choose an action")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("➕ Add Expense", use_container_width=True):
            st.session_state.page = "Add"
    with col2:
        if st.button("📊 Dashboard", use_container_width=True):
            st.session_state.page = "Dashboard"

    col3, col4 = st.columns(2)
    with col3:
        if st.button("📈 Insights", use_container_width=True):
            st.session_state.page = "Insights"
    with col4:
        if st.button("⬇️ Download Report", use_container_width=True):
            st.session_state.page = "Download"

elif page == "Add":
    st.title("➕ Add Expense")

    col1, col2 = st.columns(2)
    with col1:
        expense_date = st.date_input("Date", date.today())
        category = st.selectbox(
            "Category",
            ["Food", "Transport", "Shopping", "Entertainment", "Bills", "Education", "Health", "Other"]
        )
    with col2:
        amount = st.number_input("Amount (₹)", min_value=0.0, format="%.2f")
        description = st.text_input("Description")

    if st.button("✅ Save Expense", use_container_width=True):
        new_row = {
            "Date": expense_date,
            "Category": category,
            "Amount": amount,
            "Description": description
        }
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        save_data(df)
        st.success("Expense saved successfully")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("📊 Go to Dashboard", use_container_width=True):
            st.session_state.page = "Dashboard"
    with col2:
        if st.button("🏠 Back to Home", use_container_width=True):
            st.session_state.page = "Home"

elif page == "Dashboard":
    st.title("📊 Expense Dashboard")

    if df.empty:
        st.warning("No expenses recorded yet")
    else:
        df["Date"] = pd.to_datetime(df["Date"])
        df["Month"] = df["Date"].dt.to_period("M")

        selected_month = st.selectbox(
            "Select Month",
            sorted(df["Month"].astype(str).unique())
        )

        month_df = df[df["Month"].astype(str) == selected_month]
        total_spent = month_df["Amount"].sum()

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Spent", f"₹ {total_spent:.2f}")
        col2.metric("Month", selected_month)
        col3.metric("Entries", len(month_df))

        st.dataframe(month_df)

        col1, col2 = st.columns(2)
        with col1:
            cat_sum = month_df.groupby("Category")["Amount"].sum()
            fig1, ax1 = plt.subplots()
            ax1.pie(cat_sum, labels=cat_sum.index, autopct="%1.1f%%", startangle=90)
            ax1.axis("equal")
            st.pyplot(fig1)
        with col2:
            fig2, ax2 = plt.subplots()
            cat_sum.plot(kind="bar", ax=ax2)
            ax2.set_ylabel("Amount (₹)")
            st.pyplot(fig2)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("📈 View Insights", use_container_width=True):
            st.session_state.page = "Insights"
    with col2:
        if st.button("🏠 Back to Home", use_container_width=True):
            st.session_state.page = "Home"

elif page == "Insights":
    st.title("📈 Expense Insights")

    if df.empty:
        st.warning("No data available for insights")
    else:
        top_category = df.groupby("Category")["Amount"].sum().idxmax()
        avg_spend = df["Amount"].mean()

        st.markdown(f"""
        ### Key Observations
        - Highest spending category: **{top_category}**
        - Average expense amount: ₹ {avg_spend:.2f}

        ### Smart Financial Tips
        - Reduce spending in high-cost categories
        - Track daily expenses
        - Plan budgets in advance
        - Review monthly patterns
        """)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("⬇️ Download Report", use_container_width=True):
            st.session_state.page = "Download"
    with col2:
        if st.button("🏠 Back to Home", use_container_width=True):
            st.session_state.page = "Home"

elif page == "Download":
    st.title("⬇️ Download Expense Report")

    if df.empty:
        st.warning("No data available")
    else:
        st.download_button(
            "📥 Download CSV",
            data=df.to_csv(index=False),
            file_name="expense_report.csv",
            mime="text/csv"
        )

    if st.button("🏠 Back to Home", use_container_width=True):
        st.session_state.page = "Home"
