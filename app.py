import streamlit as st
import pandas as pd

from pm-assistant.src.ingest_excel import load_excel
from src.analyze_tickets import analyze_tickets
from src.charts import generate_charts
from src.generate_summary import generate_morning_summary
from src.ai_insights import generate_ai_insights

st.set_page_config(page_title="PM Assistant", layout="wide")

st.title("📊 AI‑Powered PM Assistant")
st.write("Upload your ticket data and generate insights, summaries, and charts.")

# -----------------------------
# Sidebar: Upload
# -----------------------------
st.sidebar.header("Upload Ticket Data")

uploaded_file = st.sidebar.file_uploader(
    "Upload your Excel file",
    type=["xlsx"]
)

# -----------------------------
# Main App Logic
# -----------------------------
if uploaded_file:
    df = load_excel(uploaded_file)

    st.subheader("Uploaded Data Preview")
    st.dataframe(df.head())

    # -----------------------------
    # Filters
    # -----------------------------
    st.sidebar.header("Filters")

    # Priority filter
    priority_options = ["All"] + sorted(df["Priority"].dropna().unique().tolist())
    selected_priority = st.sidebar.multiselect("Priority", priority_options, default=["All"])

    # Status filter
    status_options = ["All"] + sorted(df["Status"].dropna().unique().tolist())
    selected_status = st.sidebar.multiselect("Status", status_options, default=["All"])

    # Assignee filter
    assignee_options = ["All"] + sorted(df["Assignee"].dropna().unique().tolist())
    selected_assignee = st.sidebar.multiselect("Assignee", assignee_options, default=["All"])

    # Date range filter
    df["Updated"] = pd.to_datetime(df["Updated"])
    min_date = df["Updated"].min()
    max_date = df["Updated"].max()
    date_range = st.sidebar.date_input("Updated Date Range", [min_date, max_date])

    # -----------------------------
    # Apply Filters
    # -----------------------------
    filtered_df = df.copy()

    if "All" not in selected_priority:
        filtered_df = filtered_df[filtered_df["Priority"].isin(selected_priority)]

    if "All" not in selected_status:
        filtered_df = filtered_df[filtered_df["Status"].isin(selected_status)]

    if "All" not in selected_assignee:
        filtered_df = filtered_df[filtered_df["Assignee"].isin(selected_assignee)]

    start_date, end_date = date_range
    filtered_df = filtered_df[
        (filtered_df["Updated"] >= pd.to_datetime(start_date)) &
        (filtered_df["Updated"] <= pd.to_datetime(end_date))
    ]

    # -----------------------------
    # Analysis
    # -----------------------------
    st.subheader("📌 Filtered Ticket Data")
    st.dataframe(filtered_df)

    last_24h, critical, stale = analyze_tickets(filtered_df)

    # -----------------------------
    # Charts
    # -----------------------------
    st.subheader("📈 Charts")
    charts = generate_charts(filtered_df)
    for chart in charts:
        st.plotly_chart(chart, use_container_width=True)

    # -----------------------------
    # Morning Summary
    # -----------------------------
    st.subheader("📝 Morning Summary Email")

    if st.button("Generate Morning Summary"):
        with st.spinner("Generating summary..."):
            summary = generate_morning_summary(last_24h, critical, stale)
        st.success("Summary generated!")
        st.write(summary)

    # -----------------------------
    # AI Insights
    # -----------------------------
    st.subheader("🤖 AI Insights")

    if st.button("Generate AI Insights"):
        with st.spinner("Analyzing with AI..."):
            insights = generate_ai_insights(filtered_df)
        st.success("AI insights generated!")
        st.write(insights)

else:
    st.info("Please upload an Excel file to begin.")
