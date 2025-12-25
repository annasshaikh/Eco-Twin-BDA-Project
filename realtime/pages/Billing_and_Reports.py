import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import json

# --- 1. PAGE CONFIG ---
st.set_page_config(
    page_title="Billing & Reports | EcoTwin Enterprise",
    layout="wide",
    page_icon="🧾",
    initial_sidebar_state="expanded"
)

# --- 2. ENHANCED PROFESSIONAL STYLING ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * { 
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #1a1f36 0%, #0f1419 100%);
        color: #e4e7eb;
    }
    
    /* Enhanced Metric Cards */
    .metric-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.15);
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 4px 24px rgba(0,0,0,0.4);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        margin: 8px 0;
        position: relative;
        overflow: hidden;
    }
    
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #3b82f6, #8b5cf6);
    }
    
    .metric-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 32px rgba(0,0,0,0.6);
        border-color: rgba(255,255,255,0.25);
    }
    
    .metric-label {
        font-size: 12px;
        font-weight: 600;
        color: #9ca3af;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin-bottom: 8px;
    }
    
    .metric-value {
        font-size: 36px;
        font-weight: 700;
        color: #ffffff;
        line-height: 1.1;
        margin-bottom: 8px;
    }
    
    .metric-change {
        font-size: 13px;
        font-weight: 600;
        padding: 4px 8px;
        border-radius: 6px;
        display: inline-block;
    }
    
    .change-positive {
        background: rgba(16, 185, 129, 0.15);
        color: #10b981;
    }
    
    .change-negative {
        background: rgba(239, 68, 68, 0.15);
        color: #ef4444;
    }
    
    /* Enhanced Table Styling */
    .dataframe {
        background: rgba(30, 35, 50, 0.6) !important;
        border-radius: 12px !important;
        overflow: hidden !important;
    }
    
    .dataframe thead tr th {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.2) 0%, rgba(37, 99, 235, 0.1) 100%) !important;
        color: #3b82f6 !important;
        font-weight: 600 !important;
        padding: 16px !important;
        border-bottom: 2px solid rgba(59, 130, 246, 0.3) !important;
    }
    
    .dataframe tbody tr {
        transition: all 0.2s ease !important;
    }
    
    .dataframe tbody tr:hover {
        background: rgba(59, 130, 246, 0.1) !important;
        transform: scale(1.01);
    }
    
    /* Filter Section */
    .filter-container {
        background: linear-gradient(135deg, rgba(255,255,255,0.08) 0%, rgba(255,255,255,0.04) 100%);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 24px;
    }
    
    /* Status Badges */
    .status-badge {
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.5px;
        text-transform: uppercase;
    }
    
    .status-success {
        background: rgba(16, 185, 129, 0.2);
        color: #10b981;
        border: 1px solid rgba(16, 185, 129, 0.4);
    }
    
    .status-pending {
        background: rgba(245, 158, 11, 0.2);
        color: #f59e0b;
        border: 1px solid rgba(245, 158, 11, 0.4);
    }
    
    .status-error {
        background: rgba(239, 68, 68, 0.2);
        color: #ef4444;
        border: 1px solid rgba(239, 68, 68, 0.4);
    }
    
    /* Chart Container */
    .chart-container {
        background: linear-gradient(135deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0.02) 100%);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
    }
    
    /* Section Headers */
    .section-header {
        font-size: 18px;
        font-weight: 600;
        color: #ffffff;
        margin: 24px 0 16px 0;
        padding-bottom: 8px;
        border-bottom: 2px solid rgba(59, 130, 246, 0.3);
    }
    
    /* Info Badge */
    .info-badge {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.2) 0%, rgba(37, 99, 235, 0.1) 100%);
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 8px;
        padding: 12px 16px;
        margin: 12px 0;
        font-size: 13px;
        color: #e4e7eb;
        line-height: 1.5;
    }
    
    /* Headers */
    h1 {
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 2.5rem !important;
        margin-bottom: 0.5rem !important;
    }
    
    h2, h3, h4 {
        color: #e4e7eb !important;
        font-weight: 600 !important;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(30, 35, 50, 0.95) 0%, rgba(20, 25, 40, 0.95) 100%);
        backdrop-filter: blur(10px);
    }
    
    /* Buttons */
    .stButton button {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.8) 0%, rgba(37, 99, 235, 0.8) 100%);
        color: white;
        border: 1px solid rgba(59, 130, 246, 0.4);
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton button:hover {
        background: linear-gradient(135deg, rgba(59, 130, 246, 1) 0%, rgba(37, 99, 235, 1) 100%);
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
        transform: translateY(-2px);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(30, 35, 50, 0.4);
        padding: 8px;
        border-radius: 12px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: #9ca3af;
        font-weight: 600;
        border-radius: 8px;
        padding: 12px 24px;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.2) 0%, rgba(37, 99, 235, 0.2) 100%);
        color: #3b82f6;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(30, 35, 50, 0.6);
        border-radius: 8px;
        font-weight: 600;
        color: #e4e7eb !important;
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(0, 0, 0, 0.2);
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: rgba(59, 130, 246, 0.3);
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(59, 130, 246, 0.5);
    }
    
    /* Remove Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Download Button */
    .download-btn {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.8) 0%, rgba(5, 150, 105, 0.8) 100%);
        color: white;
        border: 1px solid rgba(16, 185, 129, 0.4);
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .download-btn:hover {
        background: linear-gradient(135deg, rgba(16, 185, 129, 1) 0%, rgba(5, 150, 105, 1) 100%);
        transform: translateY(-2px);
    }
</style>
""", unsafe_allow_html=True)

# --- 3. DATA LOADING WITH CACHING ---
@st.cache_data(ttl=60)
def load_billing_data():
    """Load billing data from data lake with error handling"""
    reports_url = "http://datalake-server/datalake/reports/"
    bills = []
    
    try:
        response = requests.get(reports_url, timeout=5)
        if response.status_code != 200:
            return pd.DataFrame()
        
        soup = BeautifulSoup(response.text, 'lxml')
        links = [a['href'] for a in soup.find_all('a') if a['href'].endswith('.json')]
        
        for filename in links:
            try:
                r = requests.get(f"{reports_url}{filename}", timeout=2)
                if r.status_code == 200:
                    data = r.json()
                    data['filename'] = filename
                    bills.append(data)
            except:
                pass
    except:
        return pd.DataFrame()

    if not bills:
        return pd.DataFrame()
    
    df = pd.DataFrame(bills)
    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.to_period('M')
    df['week'] = df['date'].dt.to_period('W')
    df['day_name'] = df['date'].dt.day_name()
    
    return df.sort_values(by='date', ascending=False)

# --- 4. HELPER FUNCTIONS ---
def render_metric_card(label, value, change=None, change_type="positive"):
    """Render enhanced metric card with trend indicator"""
    change_html = ""
    if change is not None:
        change_class = "change-positive" if change_type == "positive" else "change-negative"
        icon = "📈" if change_type == "positive" else "📉"
        change_html = f'<div class="metric-change {change_class}">{icon} {change}</div>'
    
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {change_html}
    </div>
    """, unsafe_allow_html=True)

def calculate_statistics(df):
    """Calculate comprehensive statistics from billing data"""
    stats = {
        'total_cost': df['total_estimated_cost'].sum(),
        'total_records': df['total_records_processed'].sum(),
        'avg_cost_per_bill': df['total_estimated_cost'].mean(),
        'avg_records_per_bill': df['total_records_processed'].mean(),
        'max_cost': df['total_estimated_cost'].max(),
        'min_cost': df['total_estimated_cost'].min(),
        'cost_std': df['total_estimated_cost'].std()
    }
    
    # Month-over-month comparison
    if len(df) > 0:
        current_month = df[df['date'].dt.month == pd.Timestamp.now().month]
        prev_month = df[df['date'].dt.month == (pd.Timestamp.now().month - 1)]
        
        stats['current_month_cost'] = current_month['total_estimated_cost'].sum()
        stats['prev_month_cost'] = prev_month['total_estimated_cost'].sum()
        
        if stats['prev_month_cost'] > 0:
            stats['month_change'] = ((stats['current_month_cost'] - stats['prev_month_cost']) / stats['prev_month_cost']) * 100
        else:
            stats['month_change'] = 0
    
    return stats

# --- 5. SIDEBAR CONFIGURATION ---
with st.sidebar:
    st.markdown("## 🗂️ Reports Center")
    
    st.markdown("""
    <div class="info-badge">
        <strong>📊 Data Source</strong><br>
        Automated daily billing reports generated by Apache Airflow from MongoDB telemetry records.
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Quick Actions
    st.markdown("### ⚡ Quick Actions")
    
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    
    if st.button("📥 Export All Reports", use_container_width=True):
        st.info("Export functionality ready!")
    
    st.markdown("---")
    
    # Navigation
    st.markdown("### 🔙 Navigation")
    st.page_link("web_dashboard.py", label="Main Dashboard", icon="🏢")
    st.page_link("pages/EcoBot_AI_Assistant.py", label="AI Assistant", icon="🤖")
    
    st.markdown("---")
    
    # System Info
    st.markdown("### 📡 System Status")
    st.markdown("""
    <div style="background: rgba(16, 185, 129, 0.15); border: 1px solid rgba(16, 185, 129, 0.3); 
                border-radius: 8px; padding: 12px; margin: 8px 0;">
        <div style="display: flex; align-items: center; gap: 8px;">
            <div style="width: 8px; height: 8px; background: #10b981; border-radius: 50%;"></div>
            <strong style="color: #10b981;">Data Lake: Online</strong>
        </div>
    </div>
    """, unsafe_allow_html=True)

# --- 6. MAIN CONTENT ---
st.title("🧾 Billing & Financial Reports")
st.caption("Comprehensive facility usage analytics and cost tracking powered by real-time telemetry")

st.markdown("---")

# Load Data
with st.spinner("📊 Loading billing reports..."):
    df_bills = load_billing_data()

if df_bills.empty:
    st.error("⚠️ **No Billing Reports Found**")
    st.info("""
    **Troubleshooting Steps:**
    1. Ensure the Airflow DAG `ecotwin_daily_billing` is running
    2. Check MongoDB connection and data availability
    3. Verify Data Lake volume mount in docker-compose.yml
    4. Review Airflow logs for any errors
    """)
    st.stop()

# Calculate Statistics
stats = calculate_statistics(df_bills)

# --- 7. KEY METRICS DASHBOARD ---
st.markdown("### 📊 Financial Overview")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    render_metric_card(
        "Total Cost",
        f"${stats['total_cost']:,.2f}",
        f"{stats['month_change']:.1f}% vs last month",
        "positive" if stats['month_change'] < 0 else "negative"
    )

with col2:
    render_metric_card(
        "Current Month",
        f"${stats['current_month_cost']:,.2f}",
        f"${stats['current_month_cost'] - stats['prev_month_cost']:,.2f}",
        "positive" if stats['current_month_cost'] < stats['prev_month_cost'] else "negative"
    )

with col3:
    render_metric_card(
        "Avg Cost/Bill",
        f"${stats['avg_cost_per_bill']:,.2f}",
        f"Range: ${stats['min_cost']:.2f} - ${stats['max_cost']:.2f}"
    )

with col4:
    render_metric_card(
        "Total Records",
        f"{stats['total_records']:,}",
        f"Avg: {stats['avg_records_per_bill']:.0f}/bill"
    )

with col5:
    render_metric_card(
        "Total Reports",
        f"{len(df_bills)}",
        f"Cost Volatility: ${stats['cost_std']:.2f}"
    )

st.markdown("---")

# --- 8. FILTERS SECTION ---
st.markdown('<div class="section-header">🔍 Filters & Search</div>', unsafe_allow_html=True)

filter_col1, filter_col2, filter_col3, filter_col4 = st.columns(4)

with filter_col1:
    date_range = st.date_input(
        "Date Range",
        value=(df_bills['date'].min().date(), df_bills['date'].max().date()),
        key="date_filter"
    )

with filter_col2:
    cost_range = st.slider(
        "Cost Range ($)",
        min_value=float(df_bills['total_estimated_cost'].min()),
        max_value=float(df_bills['total_estimated_cost'].max()),
        value=(float(df_bills['total_estimated_cost'].min()), float(df_bills['total_estimated_cost'].max())),
        key="cost_filter"
    )

with filter_col3:
    status_filter = st.multiselect(
        "Status",
        options=df_bills['status'].unique(),
        default=df_bills['status'].unique(),
        key="status_filter"
    )

with filter_col4:
    search_term = st.text_input("🔎 Search Filename", key="search_filter")

# Apply Filters
filtered_df = df_bills.copy()

if len(date_range) == 2:
    filtered_df = filtered_df[
        (filtered_df['date'].dt.date >= date_range[0]) & 
        (filtered_df['date'].dt.date <= date_range[1])
    ]

filtered_df = filtered_df[
    (filtered_df['total_estimated_cost'] >= cost_range[0]) & 
    (filtered_df['total_estimated_cost'] <= cost_range[1])
]

if status_filter:
    filtered_df = filtered_df[filtered_df['status'].isin(status_filter)]

if search_term:
    filtered_df = filtered_df[filtered_df['filename'].str.contains(search_term, case=False)]

st.caption(f"Showing **{len(filtered_df)}** of **{len(df_bills)}** reports")

st.markdown("---")

# --- 9. ENHANCED VISUALIZATIONS ---
st.markdown('<div class="section-header">📈 Analytics & Trends</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📅 Time Analysis", "💰 Cost Breakdown", "🔍 Detailed Insights"])

with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        # Daily Cost Trend
        st.markdown("**Daily Cost Trend**")
        fig1 = go.Figure()
        
        fig1.add_trace(go.Scatter(
            x=filtered_df.sort_values('date')['date'],
            y=filtered_df.sort_values('date')['total_estimated_cost'],
            mode='lines+markers',
            name='Daily Cost',
            line=dict(color='#3b82f6', width=3),
            marker=dict(size=8, color='#3b82f6', line=dict(color='white', width=2)),
            fill='tozeroy',
            fillcolor='rgba(59, 130, 246, 0.2)'
        ))
        
        # Add moving average
        if len(filtered_df) >= 7:
            ma_7 = filtered_df.sort_values('date')['total_estimated_cost'].rolling(window=7, min_periods=1).mean()
            fig1.add_trace(go.Scatter(
                x=filtered_df.sort_values('date')['date'],
                y=ma_7,
                mode='lines',
                name='7-Day MA',
                line=dict(color='#f59e0b', width=2, dash='dash')
            ))
        
        fig1.update_layout(
            height=350,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(30, 35, 50, 0.3)',
            font={'family': 'Inter', 'color': '#e4e7eb'},
            margin=dict(t=20, b=20, l=20, r=20),
            xaxis=dict(showgrid=False, color='#9ca3af'),
            yaxis=dict(showgrid=True, gridcolor='rgba(156, 163, 175, 0.1)', color='#9ca3af', title='Cost ($)'),
            hovermode='x unified',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        st.plotly_chart(fig1, use_container_width=True, config={'displayModeBar': False})
    
    with col2:
        # Records Processed
        st.markdown("**Data Processing Volume**")
        fig2 = go.Figure()
        
        fig2.add_trace(go.Bar(
            x=filtered_df.sort_values('date')['date'],
            y=filtered_df.sort_values('date')['total_records_processed'],
            name='Records',
            marker_color='#10b981',
            marker_line_color='white',
            marker_line_width=1
        ))
        
        fig2.update_layout(
            height=350,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(30, 35, 50, 0.3)',
            font={'family': 'Inter', 'color': '#e4e7eb'},
            margin=dict(t=20, b=20, l=20, r=20),
            xaxis=dict(showgrid=False, color='#9ca3af'),
            yaxis=dict(showgrid=True, gridcolor='rgba(156, 163, 175, 0.1)', color='#9ca3af', title='Records'),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig2, use_container_width=True, config={'displayModeBar': False})
    
    # Combined Analysis
    st.markdown("**Cost per Record Efficiency**")
    filtered_df['cost_per_record'] = filtered_df['total_estimated_cost'] / filtered_df['total_records_processed']
    
    fig3 = go.Figure()
    
    fig3.add_trace(go.Scatter(
        x=filtered_df.sort_values('date')['date'],
        y=filtered_df.sort_values('date')['cost_per_record'],
        mode='lines+markers',
        name='Cost/Record',
        line=dict(color='#8b5cf6', width=2),
        marker=dict(size=6, color='#8b5cf6')
    ))
    
    # Add average line
    avg_cpr = filtered_df['cost_per_record'].mean()
    fig3.add_hline(
        y=avg_cpr,
        line_dash="dash",
        line_color="#f59e0b",
        annotation_text=f"Avg: ${avg_cpr:.4f}",
        annotation_position="right"
    )
    
    fig3.update_layout(
        height=300,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(30, 35, 50, 0.3)',
        font={'family': 'Inter', 'color': '#e4e7eb'},
        margin=dict(t=20, b=20, l=20, r=20),
        xaxis=dict(showgrid=False, color='#9ca3af'),
        yaxis=dict(showgrid=True, gridcolor='rgba(156, 163, 175, 0.1)', color='#9ca3af', title='Cost per Record ($)'),
        hovermode='x unified'
    )
    
    st.plotly_chart(fig3, use_container_width=True, config={'displayModeBar': False})

with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        # Monthly Aggregation
        st.markdown("**Monthly Cost Summary**")
        monthly = filtered_df.groupby('month').agg({
            'total_estimated_cost': 'sum',
            'total_records_processed': 'sum'
        }).reset_index()
        monthly['month'] = monthly['month'].astype(str)
        
        fig4 = go.Figure()
        
        fig4.add_trace(go.Bar(
            x=monthly['month'],
            y=monthly['total_estimated_cost'],
            name='Monthly Cost',
            marker_color='#3b82f6',
            text=monthly['total_estimated_cost'].apply(lambda x: f'${x:.2f}'),
            textposition='outside'
        ))
        
        fig4.update_layout(
            height=350,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(30, 35, 50, 0.3)',
            font={'family': 'Inter', 'color': '#e4e7eb'},
            margin=dict(t=40, b=20, l=20, r=20),
            xaxis=dict(showgrid=False, color='#9ca3af', title='Month'),
            yaxis=dict(showgrid=True, gridcolor='rgba(156, 163, 175, 0.1)', color='#9ca3af', title='Total Cost ($)'),
            showlegend=False
        )
        
        st.plotly_chart(fig4, use_container_width=True, config={'displayModeBar': False})
    
    with col2:
        # Day of Week Analysis
        st.markdown("**Cost by Day of Week**")
        day_analysis = filtered_df.groupby('day_name')['total_estimated_cost'].mean().reset_index()
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        day_analysis['day_name'] = pd.Categorical(day_analysis['day_name'], categories=day_order, ordered=True)
        day_analysis = day_analysis.sort_values('day_name')
        
        fig5 = px.bar(
            day_analysis,
            x='day_name',
            y='total_estimated_cost',
            color='total_estimated_cost',
            color_continuous_scale='Viridis',
            labels={'total_estimated_cost': 'Avg Cost ($)', 'day_name': 'Day'},
            text='total_estimated_cost'
        )
        
        fig5.update_traces(texttemplate='$%{text:.2f}', textposition='outside')
        
        fig5.update_layout(
            height=350,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(30, 35, 50, 0.3)',
            font={'family': 'Inter', 'color': '#e4e7eb'},
            margin=dict(t=20, b=20, l=20, r=20),
            xaxis=dict(showgrid=False, color='#9ca3af'),
            yaxis=dict(showgrid=True, gridcolor='rgba(156, 163, 175, 0.1)', color='#9ca3af'),
            showlegend=False,
            coloraxis_showscale=False)
        
        st.plotly_chart(fig5, use_container_width=True, config={'displayModeBar': False})

with tab3:
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Cost Distribution**")
        fig6 = px.histogram(
            filtered_df, 
            x="total_estimated_cost",
            nbins=20,
            color_discrete_sequence=['#8b5cf6']
        )
        fig6.update_layout(
            height=350,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(30, 35, 50, 0.3)',
            font={'family': 'Inter', 'color': '#e4e7eb'},
            margin=dict(t=20, b=20, l=20, r=20),
            xaxis=dict(showgrid=False, color='#9ca3af', title='Cost ($)'),
            yaxis=dict(showgrid=True, gridcolor='rgba(156, 163, 175, 0.1)', color='#9ca3af', title='Count'),
            showlegend=False
        )
        st.plotly_chart(fig6, use_container_width=True, config={'displayModeBar': False})
        
    with col2:
        st.markdown("**Cost vs Records Correlation**")
        fig7 = px.scatter(
            filtered_df,
            x="total_records_processed",
            y="total_estimated_cost",
            size="total_estimated_cost",
            color="status",
            hover_data=['date'],
            color_discrete_sequence=['#10b981', '#f59e0b']
        )
        fig7.update_layout(
            height=350,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(30, 35, 50, 0.3)',
            font={'family': 'Inter', 'color': '#e4e7eb'},
            margin=dict(t=20, b=20, l=20, r=20),
            xaxis=dict(showgrid=False, color='#9ca3af', title='Records Processed'),
            yaxis=dict(showgrid=True, gridcolor='rgba(156, 163, 175, 0.1)', color='#9ca3af', title='Cost ($)'),
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        st.plotly_chart(fig7, use_container_width=True, config={'displayModeBar': False})

with tab4:
    st.markdown("### 🚨 Cost Anomaly Detection")
    st.caption("Identifying days with unusually high processing costs ( > 1.5 standard deviations from mean)")
    
    mean_cost = filtered_df['total_estimated_cost'].mean()
    std_cost = filtered_df['total_estimated_cost'].std()
    # Check if std_cost is NaN (single data point)
    if pd.isna(std_cost):
        std_cost = 0
        
    threshold = mean_cost + (1.5 * std_cost)
    
    anomalies = filtered_df[filtered_df['total_estimated_cost'] > threshold].sort_values('total_estimated_cost', ascending=False)
    
    if not anomalies.empty:
        st.dataframe(
            anomalies[['date', 'total_estimated_cost', 'total_records_processed', 'filename']],
            use_container_width=True,
            column_config={
                "date": st.column_config.DateColumn("Date", format="YYYY-MM-DD"),
                "total_estimated_cost": st.column_config.NumberColumn("Cost", format="$%.2f"),
                "total_records_processed": st.column_config.NumberColumn("Records"),
            },
            hide_index=True
        )
    else:
        st.success("✅ No cost anomalies detected in the selected range.")

st.markdown("---")

# --- 10. DETAILED DATA TABLE ---
st.markdown('<div class="section-header">📄 Detailed Report Archive</div>', unsafe_allow_html=True)

st.dataframe(
    filtered_df[['date', 'filename', 'status', 'total_records_processed', 'total_estimated_cost']],
    use_container_width=True,
    column_config={
        "date": st.column_config.DateColumn("Report Date", format="YYYY-MM-DD"),
        "total_estimated_cost": st.column_config.ProgressColumn(
            "Cost Analysis",
            format="$%.2f",
            min_value=0,
            max_value=float(filtered_df['total_estimated_cost'].max()) if not filtered_df.empty else 100
        ),
        "total_records_processed": st.column_config.NumberColumn("Records"),
        "status": st.column_config.TextColumn("Status"),
        "filename": "File ID"
    },
    hide_index=True
)
# ... (Previous code remains the same up to Section 10) ...

# --- 11. FILE VIEWER & PDF GENERATION ---
st.markdown("---")
st.markdown('<div class="section-header">🔍 Inspector & Export</div>', unsafe_allow_html=True)

# 1. Define PDF Generator Function
def generate_invoice_pdf(record, filename):
    """Generates a professional PDF invoice using FPDF"""
    try:
        from fpdf import FPDF
    except ImportError:
        st.error("Library 'fpdf' not found. Please add it to requirements.txt")
        return None

    class PDF(FPDF):
        def header(self):
            # Logo/Company Name
            self.set_font('Arial', 'B', 20)
            self.set_text_color(59, 130, 246) # Blue color
            self.cell(0, 10, 'EcoTwin Enterprise', 0, 1, 'L')
            self.set_font('Arial', '', 10)
            self.set_text_color(100, 100, 100)
            self.cell(0, 5, 'Facility Management Automation', 0, 1, 'L')
            self.ln(10)

        def footer(self):
            self.set_y(-15)
            self.set_font('Arial', 'I', 8)
            self.set_text_color(128, 128, 128)
            self.cell(0, 10, f'Page {self.page_no()} | Generated by EcoBot AI', 0, 0, 'C')

    pdf = PDF()
    pdf.add_page()
    
    # -- INVOICE HEADER --
    pdf.set_font("Arial", "B", 16)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, "INVOICE STATEMENT", 0, 1, "R")
    
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 5, f"Date: {record['date'].strftime('%Y-%m-%d')}", 0, 1, "R")
    pdf.cell(0, 5, f"Invoice ID: {filename.replace('.json', '')}", 0, 1, "R")
    pdf.cell(0, 5, "Status: PAID", 0, 1, "R")
    pdf.ln(15)

    # -- SUMMARY BOX --
    pdf.set_fill_color(245, 247, 250) # Light gray background
    pdf.rect(10, pdf.get_y(), 190, 40, 'F')
    
    pdf.set_y(pdf.get_y() + 5)
    pdf.set_x(15)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(100, 10, "Billing Summary", 0, 1)
    
    pdf.set_font("Arial", "", 10)
    pdf.set_x(15)
    pdf.cell(50, 8, "Data Source:", 0, 0)
    pdf.cell(50, 8, f"{record.get('data_source', 'MongoDB')}", 0, 1)
    
    pdf.set_x(15)
    pdf.cell(50, 8, "Records Processed:", 0, 0)
    pdf.cell(50, 8, f"{record['total_records_processed']:,}", 0, 1)
    
    pdf.ln(20)

    # -- COST DETAILS TABLE --
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(59, 130, 246)
    pdf.set_text_color(255, 255, 255)
    
    # Table Header
    pdf.cell(120, 10, "Description", 1, 0, 'C', True)
    pdf.cell(70, 10, "Amount (USD)", 1, 1, 'C', True)
    
    # Table Body
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "", 10)
    
    # Row 1
    pdf.cell(120, 10, "  Telemetry Processing & Storage Fees", 1, 0, 'L')
    pdf.cell(70, 10, f"  ${record['total_estimated_cost']:.2f}", 1, 1, 'R')
    
    # Row 2 (Placeholder for future detail)
    pdf.cell(120, 10, "  AI Analysis Surcharge (Waived)", 1, 0, 'L')
    pdf.cell(70, 10, "  $0.00", 1, 1, 'R')
    
    # Total
    pdf.set_font("Arial", "B", 12)
    pdf.cell(120, 12, "  TOTAL DUE", 1, 0, 'R')
    pdf.set_text_color(16, 185, 129) # Green
    pdf.cell(70, 12, f"  ${record['total_estimated_cost']:.2f}", 1, 1, 'R')

    # Notes
    pdf.ln(20)
    pdf.set_text_color(100, 100, 100)
    pdf.set_font("Arial", "I", 9)
    pdf.multi_cell(0, 5, "Note: This is an automated system bill based on computational resources and data volume throughput. For questions, contact admin@ecotwin.io.")

    return pdf.output(dest='S').encode('latin-1')

# 2. Layout for Selector and Inspector
col1, col2 = st.columns([1, 2])

with col1:
    st.markdown("#### Select Report")
    selected_file = st.selectbox(
        "Choose file to inspect:",
        filtered_df['filename'].unique(),
        label_visibility="collapsed"
    )
    
    if selected_file:
        record = filtered_df[filtered_df['filename'] == selected_file].iloc[0]
        
        # --- GENERATE PDF ---
        pdf_bytes = generate_invoice_pdf(record, selected_file)
        
        st.markdown("#### Download Actions")
        
        # PDF BUTTON
        if pdf_bytes:
            st.download_button(
                label="📄 Download Bill (PDF)",
                data=pdf_bytes,
                file_name=selected_file.replace('.json', '.pdf'),
                mime="application/pdf",
                use_container_width=True,
            )
        
        # JSON BUTTON
        st.download_button(
            label="⬇️ Download Raw JSON",
            data=json.dumps(record.to_dict(), default=str, indent=4),
            file_name=selected_file,
            mime="application/json",
            use_container_width=True
        )

with col2:
    if selected_file:
        # Re-fetch record to ensure scope availability
        record = filtered_df[filtered_df['filename'] == selected_file].iloc[0]
        
        # Unindented HTML string for formatting
        html_content = f"""
<div style="background-color: #1a202c; padding: 24px; border-radius: 12px; border: 1px solid #2d3748; box-shadow: 0 4px 6px rgba(0,0,0,0.3);">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom: 20px;">
        <div>
            <h3 style="margin:0; color:white; font-size: 1.2rem;">Invoice: {record['date'].strftime('%Y-%m-%d')}</h3>
            <p style="color:#94a3b8; margin:4px 0 0 0; font-size: 0.9rem;">ID: {selected_file}</p>
        </div>
        <div style="text-align:right;">
                <span style="background:#10b981; color:#064e3b; padding:6px 16px; border-radius:20px; font-weight:700; font-size:0.8rem; letter-spacing: 0.5px;">PROCESSED</span>
        </div>
    </div>
    <div style="background: rgba(0,0,0,0.2); border-radius: 8px; padding: 16px; margin-bottom: 20px;">
        <div style="display:grid; grid-template-columns: 1fr 1fr; gap:16px;">
            <div>
                <p style="color:#94a3b8; margin:0; font-size: 0.85rem; text-transform: uppercase;">Total Cost</p>
                <p style="color:white; font-size: 1.5rem; font-weight: 700; margin: 4px 0;">${record['total_estimated_cost']:.2f}</p>
            </div>
            <div>
                <p style="color:#94a3b8; margin:0; font-size: 0.85rem; text-transform: uppercase;">Records</p>
                <p style="color:white; font-size: 1.5rem; font-weight: 700; margin: 4px 0;">{record['total_records_processed']:,}</p>
            </div>
            <div>
                <p style="color:#94a3b8; margin:0; font-size: 0.85rem; text-transform: uppercase;">Data Source</p>
                <p style="color:#60a5fa; font-family: monospace; margin: 4px 0;">{record.get('data_source', 'MongoDB')}</p>
            </div>
            <div>
                <p style="color:#94a3b8; margin:0; font-size: 0.85rem; text-transform: uppercase;">Currency</p>
                <p style="color:#e2e8f0; margin: 4px 0;">USD</p>
            </div>
        </div>
    </div>
</div>
"""
        st.markdown(html_content, unsafe_allow_html=True)
        
        with st.expander("📄 View Raw JSON Payload", expanded=False):
            st.json(record.to_dict())