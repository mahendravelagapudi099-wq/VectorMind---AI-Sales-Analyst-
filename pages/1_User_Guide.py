import streamlit as st
import pandas as pd
from config import DASHBOARD_CONFIG

st.set_page_config(
    page_title="User Guide | VectorMind",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Dark Mode Styling (Matching Dashboard)
st.markdown("""
<style>
    .reportview-container {
        background: #0e1117;
        color: white;
    }
    .stApp {
        background-color: #0e1117;
        color: white;
    }
    .instruction-box {
        padding: 15px;
        background-color: #262730;
        border-radius: 5px;
        margin-bottom: 10px;
        border: 1px solid #4a4a4a;
    }
    h1, h2, h3 {
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.title("📚 VectorMind User Guide")
st.markdown("Welcome to **VectorMind AI Sales Analyst**.Follow this step-by-step guide to master your analytics dashboard.")
st.divider()

# Step 1: Getting Started
with st.expander("🚀 Step 1: Getting Started (Upload Data)", expanded=True):
    st.markdown("""
    ### 1. Prepare Your Data
    VectorMind works best with **CSV**, **Excel**, or **JSON** files.
    
    **Recommended Columns:**
    For the most powerful insights, your file should have these columns:
    *   📅 **Date:** (e.g., `2024-03-01`)
    *   💰 **Revenue:** (e.g., `1200.50`)
    *   📦 **Units:** (e.g., `5`)
    *   🌏 **Region:** (e.g., `North`, `South`)
    *   🏷️ **Product:** (e.g., `Widget A`)

    ### 2. Upload
    *   Go to the **Home** page.
    *   Click **Using Sample Data** to test immediately, or
    *   Drag and drop your file into the **file uploader** in the sidebar.
    """)

# Step 2: Analytics Dashboard
with st.expander("📊 Step 2: Understanding the Dashboard"):
    st.markdown("""
    Once data is loaded, you will see three main sections:
    
    *   **KPI Cards:** Top-level metrics (Total Revenue, Total Orders, etc.).
    *   **Sales Trends:** Interactive charts showing performance over time.
    *   **Regional Map:** A heatmap showing where your sales are coming from.
    
    💡 **Tip:** Hover over any chart to see exact numbers!
    """)

# Step 3: Generating Reports
with st.expander("📄 Step 3: Generating PDF Reports"):
    st.markdown("""
    Create professional C-Suite ready reports in seconds.
    
    1.  Look for the **🎯 Actions** section in the main dashboard.
    2.  Click the **📄 Generate Report** button.
    3.  Wait for the AI to analyze your data (approx. 10-20 seconds).
    4.  A **Download PDF** button will appear.
    
    The report includes:
    *   **Executive Summary** written by AI.
    *   **KPI Tables** formatted professionally.
    *   **Sales Forecasts** for the next 7 and 30 days.
    """)

# Step 4: Ask AI Anything
with st.expander("🤖 Step 4: Ask AI Anything"):
    st.markdown("""
    Have a specific question? Don't dig through spreadsheets—just ask!
    
    *   Scroll to the **"Ask AI Anything"** section at the bottom.
    *   Type questions like:
        > *"Why did sales drop in March?"*
        > *"Which region is growing the fastest?"*
        > *"Summarize the performance of Product A."*
    *   The AI reads your data and gives a direct answer.
    """)

# Step 5: Alerts & Monitoring
with st.expander("🚨 Step 5: Alerts & Monitoring"):
    st.markdown("""
    VectorMind automatically watches your data for issues.
    
    The **System Alerts** section (bottom right) will automaticallyflag:
    *   📉 **Revenue Drops:** Sudden crashes in sales.
    *   ⚠️ **Anomalies:** Unusual transactions.
    *   📦 **Low Stock:** Products with declining sales velocity.
    
    **Severity Levels:**
    *   **HIGH:** Requires immediate attention.
    *   **MEDIUM:** Worth investigating.
    *   **LOW:** informational warning.
    """)

st.divider()
st.info("Ready to begin? Click **Home** in the sidebar to return to the dashboard!")
