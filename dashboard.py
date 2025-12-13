"""
VectorMind Dashboard
Streamlit-based interactive dashboard
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import logging
import re
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv

# Initialize logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

from config import DASHBOARD_CONFIG, LLM_CONFIG, REPORTS_DIR
from data.data_loader import DataLoader
from analytics.analytics_engine import AnalyticsEngine
from forecasting.forecast_engine import ForecastEngine
from rag.rag_pipeline import RAGPipeline
from llm.llm_client import LLMClient
from agents.report_agent import ReportAgent
from agents.alert_agent import AlertAgent

# Page configuration
st.set_page_config(
    page_title=DASHBOARD_CONFIG["title"],
    page_icon=DASHBOARD_CONFIG["page_icon"],
    layout=DASHBOARD_CONFIG["layout"],
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
        color: white;
    }
    .metric-card {
        background-color: #262730;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        text-align: center;
        border: 1px solid #4a4a4a;
    }
    .metric-card h2, .metric-card h3, .metric-card p {
        color: white !important;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #1f4788;
        color: white;
        border: none;
    }
    /* Make expanders and other text clearer in dark mode */
    .streamlit-expanderHeader {
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Session State
if 'data_loaded' not in st.session_state:
    st.session_state.data_loaded = False
if 'df' not in st.session_state:
    st.session_state.df = None
# Store the raw dataframe to allow re-mapping
if 'raw_df' not in st.session_state:
    st.session_state.raw_df = None
if 'analytics' not in st.session_state:
    st.session_state.analytics = {}
if 'mapping_mode' not in st.session_state:
    st.session_state.mapping_mode = False

def load_data(uploaded_file):
    """Load and process uploaded file"""
    # Save uploaded file temporarily
    temp_path = Path("temp_upload" + Path(uploaded_file.name).suffix)
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    loader = DataLoader()
    try:
        # We need to access the raw load first for mapping
        loader.load(temp_path)
        # Store processed df
        st.session_state.df = loader.data 
        st.session_state.data_loaded = True
        
        # Also store raw for mapping UI (Re-read to get raw)
        if temp_path.suffix == '.csv':
            st.session_state.raw_df = pd.read_csv(temp_path)
        elif temp_path.suffix == '.json':
            st.session_state.raw_df = pd.read_json(temp_path)
        elif temp_path.suffix == '.parquet':
            st.session_state.raw_df = pd.read_parquet(temp_path)
        
        # Cleanup
        if temp_path.exists():
            temp_path.unlink()
            
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return

# Sidebar
with st.sidebar:
    st.title(f"{DASHBOARD_CONFIG['page_icon']} {DASHBOARD_CONFIG['title']}")
    
    uploaded_file = st.file_uploader("Upload Sales Data", type=['csv', 'json', 'parquet'])
    
    if uploaded_file:
        if st.button("Load Data"):
            load_data(uploaded_file)
            
    if st.session_state.data_loaded:
        st.success("Data Loaded Successfully!")
        

    st.divider()
    
    # Cohere Settings
    st.subheader("🤖 LLM Settings")
    st.info(f"Using **Leo {LLM_CONFIG['model']}**")
    
    st.divider()
    
    # Actions
    st.subheader("🎯 Actions")
    
    if st.button("🔄 Refresh Analytics"):
        if st.session_state.data_loaded:
            st.rerun()
    
    if st.button("📄 Generate Report"):
        if st.session_state.data_loaded:
            with st.spinner("Generating report... (Powered by Leo)"):
                try:
                    # 1. Get Insights
                    rag = RAGPipeline()
                    # Ensure data is indexed for context
                    if rag.get_stats()['total_documents'] == 0:
                        rag.index_data(st.session_state.df, clear_existing=True)
                    
                    llm = LLMClient() # Now assumes Cohere via config
                    
                    if llm.check_connection():
                        insights = llm.generate_insights(st.session_state.analytics)
                    else:
                        insights = "AI insights unavailable (Cohere connection failed)"
                        st.warning("Cohere API check failed. Report will lack AI insights.")

                    # 2. Generate PDF
                    report_agent = ReportAgent(reports_dir=str(REPORTS_DIR))
                    
                    forecast_engine = ForecastEngine(st.session_state.df)
                    forecasts = forecast_engine.forecast_all([7, 30])
                    
                    report_path = report_agent.generate_report(
                        analytics_data=st.session_state.analytics,
                        forecast_data=forecasts,
                        llm_insights=insights,
                        report_type="weekly"
                    )
                    st.session_state.report_path = report_path
                    st.success(f"Report generated successfully!")
                    
                except Exception as e:
                    st.error(f"Failed to generate report: {str(e)}")

    # Persistent Download Button
    if 'report_path' in st.session_state and st.session_state.report_path:
        report_path = st.session_state.report_path
        if Path(report_path).exists():
            st.markdown(f"**Ready:** `{Path(report_path).name}`")
            with open(report_path, "rb") as pdf_file:
                st.download_button(
                    label="⬇️ Download PDF",
                    data=pdf_file,
                    file_name=Path(report_path).name,
                    mime="application/pdf"
                )

# Main content
if not st.session_state.data_loaded:
    st.info("👆 Upload a sales data file to get started")
    
    # Show sample data format
    with st.expander("📋 Expected Data Format"):
        st.markdown("""
        **Universal Data Support** 🌍
        
        VectorMind is designed to handle **any sales dataset**. 
        Simply upload your file, and our AI will automatically detect and normalize your columns.
        
        **Supported Formats:**
        - CSV (`.csv`)
        - Excel / JSON (`.json`)
        - Parquet (`.parquet`)
        
        ---
        
        **🏆 Recommended Format for Best Results**
        For the most accurate AI insights, try to include these columns:
        
        | Column | Description | Example |
        | :--- | :--- | :--- |
        | **Date** | Transaction date | `2024-03-15` |
        | **Revenue** | Sales amount | `1250.00` |
        | **Product** | Item name | `Wireless Headphones` |
        | **Quantity** | Units sold | `2` |
        | **Region** | Customer location | `North America` |
        """)
else:
    df = st.session_state.df
    
    # Run analytics
    with st.spinner("Computing analytics..."):
        engine = AnalyticsEngine(df)
        analytics = engine.compute_all()
        st.session_state.analytics = analytics
        
        forecast_engine = ForecastEngine(df)
        forecasts = forecast_engine.forecast_all([7, 30])
        trend = forecast_engine.get_trend()
        
        # Run alerts
        alert_agent = AlertAgent()
        alerts = alert_agent.run_all_checks(df)
    
    # KPI Cards
    st.subheader("📈 Key Performance Indicators")
    
    kpis = analytics['kpis']
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Revenue",
            f"${kpis['total_revenue']:,.0f}",
            delta=None
        )
    
    with col2:
        st.metric(
            "Total Units",
            f"{kpis['total_units']:,}",
            delta=None
        )
    
    with col3:
        st.metric(
            "Total Orders",
            f"{kpis['total_orders']:,}",
            delta=None
        )
    
    with col4:
        st.metric(
            "Avg Order Value",
            f"${kpis['avg_order_value']:.2f}",
            delta=None
        )
    
    st.divider()
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Revenue Over Time")
        
        if 'time_series' in analytics and analytics['time_series']:
            ts_data = pd.DataFrame(analytics['time_series']['daily_revenue'])
            if not ts_data.empty:
                fig = px.line(
                    ts_data,
                    x='date',
                    y='revenue',
                    title='Daily Revenue Trend'
                )
                fig.update_layout(
                    xaxis_title="Date",
                    yaxis_title="Revenue ($)",
                    hovermode='x unified'
                )
                st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🌍 Revenue by Region")
        
        if 'regional' in analytics and analytics['regional']:
            regional_df = pd.DataFrame(analytics['regional']['by_region'])
            if not regional_df.empty:
                # Ensure correct types for plotting
                regional_df['revenue'] = regional_df['revenue'].astype(float)
                regional_df['region'] = regional_df['region'].astype(str)
                
                fig = px.bar(
                    regional_df,
                    x='region',
                    y='revenue',
                    title='Regional Performance',
                    color='revenue',
                    color_continuous_scale='Blues'
                )
                fig.update_layout(
                    xaxis_title="Region",
                    yaxis_title="Revenue ($)"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No regional data available to chart.")
    
    # Product Analysis
    st.subheader("📦 Top Products")
    
    if 'products' in analytics and analytics['products']:
        products_df = pd.DataFrame(analytics['products']['by_product'])
        if not products_df.empty:
            fig = px.pie(
                products_df.head(5),
                values='revenue',
                names='product',
                title='Revenue Distribution by Product'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # Forecast
    st.subheader("🔮 Sales Forecast")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Trend", trend.replace('_', ' ').title())
    
    with col2:
        forecast_days = st.selectbox("Forecast Period", [7, 30])
    
    if f'{forecast_days}_day' in forecasts:
        forecast_df = pd.DataFrame(forecasts[f'{forecast_days}_day'])
        if not forecast_df.empty:
            fig = px.line(
                forecast_df,
                x='date',
                y='forecast',
                title=f'{forecast_days}-Day Revenue Forecast'
            )
            fig.update_layout(
                xaxis_title="Date",
                yaxis_title="Forecasted Revenue ($)"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # Alerts
    st.subheader("⚠️ Alerts & Monitoring")
    
    total_alerts_count = alerts['total_alerts']
    
    if total_alerts_count > 0:
        alert_list = alerts['alerts']
        
        # Display all alerts (Simple & Clean)
        max_display = 10 # Cap at 10 to avoid flooding
        for alert in alert_list[:max_display]:
            severity_class = f"alert-{alert['severity']}"
            st.markdown(
                f'<div class="alert-box {severity_class}"><strong>[{alert["severity"].upper()}]</strong> {alert["message"]}</div>',
                unsafe_allow_html=True
            )
        
        if total_alerts_count > max_display:
            st.info(f"...and {total_alerts_count - max_display} more alerts.")
        
        # Recommendations
        recommendations = alert_agent.get_recommendations(alerts['alerts'])
        if recommendations:
            st.subheader("💡 Recommendations")
            for rec in recommendations:
                st.markdown(f"• {rec}")
    else:
        st.success("✓ No alerts detected. All metrics are within normal ranges.")
    
    st.divider()
    
    # AI Insights Panel
    st.subheader("🤖 Ask AI Anything")
    
    user_question = st.text_input(
        "Ask a question about your sales data:",
        placeholder="e.g., What are the trends in the North region?"
    )
    
    if user_question:
        with st.spinner("Thinking... (Powered by Leo)"):
            try:
                # Initialize RAG and LLM
                rag = RAGPipeline()
                
                # Index data if not already done
                if rag.get_stats()['total_documents'] == 0:
                    rag.index_data(df, clear_existing=True)
                
                # Get context
                context = rag.get_context_for_llm(user_question)
                
                # AUGMENT CONTEXT with hard numbers (The Fix)
                # 1. Broad Analytics Context
                if 'analytics' in st.session_state:
                    analytics_summary = json.dumps(st.session_state.analytics, indent=2, default=str)
                    context = f"RAG CONTEXT:\n{context}\n\nCALCULATED METRICS:\n{analytics_summary}"
                
                # 2. TARGETED DATE CONTEXT (New Feature for Granularity)
                # Parse date from query (simplified regex for YYYY-MM-DD or Month DD)
                # Note: This is a basic parser. For production, use dateparser library.
                try:
                    target_date = None
                    
                    # Regex for "November 4" or "Nov 4"
                    date_match = re.search(r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(\d{1,2})', user_question, re.IGNORECASE)
                    
                    if date_match:
                        month_str = date_match.group(1)
                        day_str = date_match.group(2)
                        # Assume current year if not specified, or infer from data later
                        current_year = datetime.now().year
                        date_str = f"{month_str} {day_str} {current_year}"
                        target_date = datetime.strptime(date_str, "%b %d %Y")
                    
                    # If found, fetch specific rows
                    if target_date:
                         # Adjust year if data is from a different year (simple heuristic: look at df)
                        if not df.empty and 'date' in df.columns:
                            data_year = pd.to_datetime(df['date'].iloc[0]).year
                            if data_year != target_date.year:
                                target_date = target_date.replace(year=data_year)

                        # Define range: Target date AND previous date (for comparison)
                        dates_to_check = [target_date - timedelta(days=1), target_date]
                        
                        specific_context = []
                        for d in dates_to_check:
                            d_key = d.strftime('%Y-%m-%d')
                            # Filter df
                            # Ensure df['date'] is datetime
                            temp_df = df.copy()
                            temp_df['date'] = pd.to_datetime(temp_df['date'])
                            
                            day_data = temp_df[temp_df['date'].dt.date == d.date()]
                            
                            if not day_data.empty:
                                specific_context.append(f"\n--- DATA FOR {d_key} ---")
                                for _, row in day_data.iterrows():
                                    # Create a concise string
                                    row_str = f"Product: {row.get('product', 'N/A')}, Region: {row.get('region', 'N/A')}, Revenue: {row.get('revenue', 0)}, Units: {row.get('units', 0)}"
                                    specific_context.append(row_str)
                        
                        if specific_context:
                            context += "\n\nSPECIFIC DAILY RECORDS (Use this to explain changes):\n" + "\n".join(specific_context)
                            
                except Exception as e:
                    logger.warning(f"Date extraction failed: {e}")
                
                # Query LLM
                llm = LLMClient() # Using default model from config
                
                if llm.check_connection():
                    # Get forecasts from scope (computed above in main block)
                    current_forecasts = locals().get('forecasts', {})
                    answer = llm.analyze_sales(context, user_question, forecast_context=current_forecasts)
                    st.markdown(f"**Answer:** {answer}")
                else:
                    st.error("❌ Cohere API connection failed. Check your API key.")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #666; padding: 2rem;'>
    <p>VectorMind - AI Sales Analyst | Powered by Cohere + ChromaDB</p>
    <p>100% Free • 100% Cloud-Powered • 100% Private</p>
</div>
""", unsafe_allow_html=True)
