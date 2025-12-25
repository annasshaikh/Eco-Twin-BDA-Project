import streamlit as st
import redis
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from streamlit_autorefresh import st_autorefresh
from datetime import datetime
import requests
#hello
# --- 1. PAGE CONFIG ---
st.set_page_config(
    page_title="EcoTwin Enterprise | Real-Time Monitoring", 
    layout="wide", 
    page_icon="🏢",
    initial_sidebar_state="expanded"
)

# Auto-refresh every 5 seconds
st_autorefresh(interval=5000, key="data_refresh")

# --- 2. PROFESSIONAL THEME ---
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
    
    /* Professional Card Design */
    .metric-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.1) 0%, rgba(255,255,255,0.05) 100%);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.15);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 24px rgba(0,0,0,0.4);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        margin: 8px 0;
    }
    
    .metric-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 32px rgba(0,0,0,0.6);
        border-color: rgba(255,255,255,0.25);
    }
    
    /* Metric Typography */
    .metric-label {
        font-size: 13px;
        font-weight: 600;
        color: #9ca3af;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin-bottom: 8px;
    }
    
    .metric-value {
        font-size: 32px;
        font-weight: 700;
        color: #ffffff;
        line-height: 1.1;
        margin-bottom: 4px;
    }
    
    .metric-unit {
        font-size: 16px;
        color: #6b7280;
        font-weight: 500;
        margin-left: 6px;
    }
    
    .metric-status {
        font-size: 13px;
        font-weight: 500;
        margin-top: 8px;
        padding: 4px 10px;
        border-radius: 6px;
        display: inline-block;
    }
    
    /* Color-coded Status */
    .status-excellent { background: rgba(16, 185, 129, 0.15); color: #10b981; }
    .status-good { background: rgba(59, 130, 246, 0.15); color: #3b82f6; }
    .status-warning { background: rgba(245, 158, 11, 0.15); color: #f59e0b; }
    .status-critical { background: rgba(239, 68, 68, 0.15); color: #ef4444; }
    
    /* Alert System */
    .alert-container {
        background: linear-gradient(135deg, rgba(30, 30, 40, 0.95) 0%, rgba(20, 20, 30, 0.95) 100%);
        border-radius: 10px;
        padding: 16px;
        margin: 10px 0;
        border-left: 4px solid;
        backdrop-filter: blur(10px);
    }
    
    .alert-critical { 
        border-left-color: #ef4444;
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(30, 30, 40, 0.95) 100%);
    }
    .alert-warning { 
        border-left-color: #f59e0b;
        background: linear-gradient(135deg, rgba(245, 158, 11, 0.1) 0%, rgba(30, 30, 40, 0.95) 100%);
    }
    .alert-info { 
        border-left-color: #3b82f6;
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(30, 30, 40, 0.95) 100%);
    }
    
    /* Sensor Grid */
    .sensor-mini {
        background: rgba(30, 35, 50, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 8px;
        padding: 14px;
        text-align: center;
        transition: all 0.2s ease;
    }
    
    .sensor-mini:hover {
        background: rgba(40, 45, 60, 0.8);
        border-color: rgba(59, 130, 246, 0.5);
        transform: scale(1.02);
    }
    
    .sensor-label {
        font-size: 11px;
        color: #9ca3af;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 6px;
        font-weight: 600;
    }
    
    .sensor-value {
        font-size: 20px;
        font-weight: 700;
        color: #ffffff;
    }
    
    /* Headers */
    h1 {
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 2.5rem !important;
        margin-bottom: 1rem !important;
    }
    
    h2, h3 {
        color: #e4e7eb !important;
        font-weight: 600 !important;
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
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(30, 35, 50, 0.95) 0%, rgba(20, 25, 40, 0.95) 100%);
        backdrop-filter: blur(10px);
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(30, 35, 50, 0.6);
        border-radius: 8px;
        font-weight: 600;
        color: #e4e7eb !important;
    }
    
    /* Remove Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Badge Styles */
    .badge {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    
    .badge-online {
        background: rgba(16, 185, 129, 0.2);
        color: #10b981;
        border: 1px solid rgba(16, 185, 129, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# --- 3. INITIALIZE SESSION STATE ---
if "history" not in st.session_state:
    st.session_state.history = {}

if "alert_thresholds" not in st.session_state:
    st.session_state.alert_thresholds = {
        "temp_max": 24.0,
        "temp_min": 18.0,
        "co2_max": 1000,
        "power_factor_min": 0.90,
        "equipment_health_min": 80.0,
        "comfort_min": 70.0,
        "load_max": 500.0,
        "aqi_max": 100
    }

if "active_alerts" not in st.session_state:
    st.session_state.active_alerts = []

# --- 4. REDIS CONNECTION ---
r = redis.Redis(host='redis', port=6379, decode_responses=True)
buildings = ["Building-A-HQ", "Building-B-Lab", "Building-C-Warehouse"]

# --- 5. DATA FETCH & ALERT GENERATION ---
def check_alerts(curr, building_id):
    """Generate alerts based on current metrics and thresholds"""
    alerts = []
    t = st.session_state.alert_thresholds
    
    temp = curr.get('b_indoor_temp', 21)
    if temp > t['temp_max']:
        alerts.append({
            'level': 'critical',
            'building': building_id,
            'metric': 'Temperature',
            'message': f"High temperature detected: {temp}°C",
            'value': temp,
            'timestamp': datetime.now()
        })
    elif temp < t['temp_min']:
        alerts.append({
            'level': 'warning',
            'building': building_id,
            'metric': 'Temperature',
            'message': f"Low temperature detected: {temp}°C",
            'value': temp,
            'timestamp': datetime.now()
        })
    
    co2 = curr.get('ieq_co2_ppm', 400)
    if co2 > t['co2_max']:
        alerts.append({
            'level': 'warning',
            'building': building_id,
            'metric': 'Air Quality',
            'message': f"Elevated CO2 levels: {co2} ppm",
            'value': co2,
            'timestamp': datetime.now()
        })
    
    pf = curr.get('elec_power_factor', 0.95)
    if pf < t['power_factor_min']:
        alerts.append({
            'level': 'info',
            'building': building_id,
            'metric': 'Power Quality',
            'message': f"Low power factor: {pf:.2f}",
            'value': pf,
            'timestamp': datetime.now()
        })
    
    health = curr.get('b_equip_health', 100)
    if health < t['equipment_health_min']:
        alerts.append({
            'level': 'warning',
            'building': building_id,
            'metric': 'Equipment',
            'message': f"Equipment health degraded: {health:.1f}%",
            'value': health,
            'timestamp': datetime.now()
        })
    
    comfort = curr.get('b_comfort_index', 100)
    if comfort < t['comfort_min']:
        alerts.append({
            'level': 'info',
            'building': building_id,
            'metric': 'Comfort',
            'message': f"Comfort index below target: {comfort:.1f}",
            'value': comfort,
            'timestamp': datetime.now()
        })
    
    load = curr.get('b_load_kw', 0)
    if load > t['load_max']:
        alerts.append({
            'level': 'critical',
            'building': building_id,
            'metric': 'Power',
            'message': f"High power demand: {load:.1f} kW",
            'value': load,
            'timestamp': datetime.now()
        })
    
    aqi = curr.get('b_indoor_aqi', 50)
    if aqi > t['aqi_max']:
        alerts.append({
            'level': 'warning',
            'building': building_id,
            'metric': 'Air Quality',
            'message': f"Poor indoor air quality: AQI {aqi}",
            'value': aqi,
            'timestamp': datetime.now()
        })
    
    return alerts

def update_state():
    """Fetch data from Redis and update session state"""
    st.session_state.active_alerts = []
    
    for bid in buildings:
        raw = r.get(f"live:{bid}")
        if raw:
            try:
                d = json.loads(raw)
                d['ui_time'] = datetime.now().strftime("%H:%M:%S")
                
                if bid not in st.session_state.history:
                    st.session_state.history[bid] = []
                
                st.session_state.history[bid].append(d)
                
                if len(st.session_state.history[bid]) > 60:
                    st.session_state.history[bid].pop(0)
                
                alerts = check_alerts(d, bid)
                st.session_state.active_alerts.extend(alerts)
                
            except Exception as e:
                st.error(f"Error parsing data for {bid}: {e}")

update_state()

# --- 6. HELPER FUNCTIONS ---
def render_metric_card(label, value, unit="", status=None, color="blue"):
    """Render a professional metric card"""
    color_map = {
        'blue': '#3b82f6',
        'green': '#10b981',
        'orange': '#f59e0b',
        'red': '#ef4444',
        'purple': '#8b5cf6',
        'cyan': '#06b6d4'
    }
    
    border_color = color_map.get(color, '#3b82f6')
    
    status_html = ""
    if status:
        status_class = f"status-{status}"
        status_text = status.upper()
        status_html = f'<div class="metric-status {status_class}">{status_text}</div>'
    
    st.markdown(f"""
    <div class="metric-card" style="border-left: 3px solid {border_color};">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}<span class="metric-unit">{unit}</span></div>
        {status_html}
    </div>
    """, unsafe_allow_html=True)

def render_sensor_mini(label, value, unit=""):
    """Render mini sensor display"""
    st.markdown(f"""
    <div class="sensor-mini">
        <div class="sensor-label">{label}</div>
        <div class="sensor-value">{value}<span style="font-size:13px; color:#6b7280; margin-left:2px;">{unit}</span></div>
    </div>
    """, unsafe_allow_html=True)

def render_gauge(val, title, min_v, max_v, color="#3b82f6"):
    """Render a professional gauge chart"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=val,
        title={'text': title, 'font': {'size': 16, 'color': '#e4e7eb', 'family': 'Inter'}},
        number={'font': {'size': 28, 'color': '#ffffff', 'family': 'Inter'}},
        gauge={
            'axis': {'range': [min_v, max_v], 'tickcolor': '#9ca3af', 'tickfont': {'color': '#9ca3af', 'size': 10}},
            'bar': {'color': color, 'thickness': 0.7},
            'bgcolor': "rgba(30, 35, 50, 0.3)",
            'borderwidth': 0,
            'steps': [
                {'range': [min_v, (max_v-min_v)*0.5 + min_v], 'color': 'rgba(16, 185, 129, 0.15)'},
                {'range': [(max_v-min_v)*0.5 + min_v, (max_v-min_v)*0.75 + min_v], 'color': 'rgba(245, 158, 11, 0.15)'},
                {'range': [(max_v-min_v)*0.75 + min_v, max_v], 'color': 'rgba(239, 68, 68, 0.15)'}
            ],
            'threshold': {
                'line': {'color': 'white', 'width': 2},
                'thickness': 0.75,
                'value': val
            }
        }
    ))
    fig.update_layout(
        height=220,
        margin=dict(t=50, b=10, l=20, r=20),
        paper_bgcolor="rgba(0,0,0,0)",
        font={'family': 'Inter', 'color': '#e4e7eb'}
    )
    return fig

# --- 7. SIDEBAR ---
with st.sidebar:
    st.markdown("## ⚙️ System Configuration")
    
    st.markdown('<span class="badge badge-online">● SYSTEM ONLINE</span>', unsafe_allow_html=True)
    st.caption(f"Last Update: {datetime.now().strftime('%H:%M:%S')}")
    
    st.markdown("---")
    
    with st.expander("🌡️ Temperature Thresholds", expanded=False):
        st.session_state.alert_thresholds['temp_max'] = st.number_input(
            "Maximum Temperature (°C)", 
            value=st.session_state.alert_thresholds['temp_max'],
            min_value=15.0, max_value=30.0, step=0.5
        )
        st.session_state.alert_thresholds['temp_min'] = st.number_input(
            "Minimum Temperature (°C)",
            value=st.session_state.alert_thresholds['temp_min'],
            min_value=15.0, max_value=25.0, step=0.5
        )
    
    with st.expander("🌫️ Air Quality Thresholds", expanded=False):
        st.session_state.alert_thresholds['co2_max'] = st.number_input(
            "Maximum CO2 (ppm)",
            value=st.session_state.alert_thresholds['co2_max'],
            min_value=400, max_value=2000, step=100
        )
        st.session_state.alert_thresholds['aqi_max'] = st.number_input(
            "Maximum AQI",
            value=st.session_state.alert_thresholds['aqi_max'],
            min_value=50, max_value=200, step=10
        )
    
    with st.expander("⚡ Power Thresholds", expanded=False):
        st.session_state.alert_thresholds['load_max'] = st.number_input(
            "Maximum Load (kW)",
            value=st.session_state.alert_thresholds['load_max'],
            min_value=100.0, max_value=1000.0, step=50.0
        )
        st.session_state.alert_thresholds['power_factor_min'] = st.number_input(
            "Minimum Power Factor",
            value=st.session_state.alert_thresholds['power_factor_min'],
            min_value=0.8, max_value=1.0, step=0.01
        )
    
    st.markdown("---")
    st.markdown("### 🤖 AI Assistant")
    st.page_link("pages/EcoBot_AI_Assistant.py", label="Open EcoBot Chat", icon="🤖")
    
    st.markdown("---")
    st.markdown("### 🧾 Billing & Reports")
    st.page_link("pages/Billing_and_Reports.py", label="View Billing Dashboard", icon="🧾")

# --- 8. MAIN DASHBOARD ---
st.title("🏢 EcoTwin Enterprise Dashboard")
st.caption("Real-Time Building Performance Monitoring & Analytics")

# Portfolio Overview
st.markdown("### 📊 Portfolio Overview")
try:
    portfolio_load = float(r.get("portfolio_total_load") or 0)
    portfolio_cost = float(r.get("portfolio_total_cost") or 0)
    portfolio_carbon = float(r.get("portfolio_total_carbon") or 0)
    
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    
    with col1:
        render_metric_card("Total Load", f"{portfolio_load:.1f}", "kW", status="good", color="blue")
    with col2:
        render_metric_card("Cost Rate", f"£{portfolio_cost:.2f}", "/hr", color="orange")
    with col3:
        render_metric_card("Carbon", f"{portfolio_carbon:.2f}", "kg CO₂", color="red")
    with col4:
        render_metric_card("Efficiency", "94.2", "%", status="excellent", color="green")
    with col5:
        render_metric_card("Comfort", "88.5", "%", status="good", color="purple")
    with col6:
        render_metric_card("Uptime", "99.8", "%", status="excellent", color="cyan")
        
except Exception as e:
    st.error(f"⚠️ Error fetching portfolio data: {e}")

st.markdown("---")

# Main Content Area
main_col, alert_col = st.columns([7, 3])

with main_col:
    tabs = st.tabs(buildings)
    
    for i, bid in enumerate(buildings):
        with tabs[i]:
            hist = st.session_state.history.get(bid, [])
            
            if not hist:
                st.info(f"⏳ Waiting for data stream from {bid}...")
                continue
            
            curr = hist[-1]
            
            # Key Metrics Row
            st.markdown("#### Key Performance Indicators")
            c1, c2, c3, c4 = st.columns(4)
            
            with c1:
                st.plotly_chart(
                    render_gauge(curr.get('b_equip_health', 0), "Equipment Health", 0, 100, "#10b981"),
                    use_container_width=True, config={'displayModeBar': False}, key=f"gauge_health_{bid}"
                )
            
            with c2:
                st.plotly_chart(
                    render_gauge(curr.get('b_comfort_index', 0), "Comfort Index", 0, 100, "#3b82f6"),
                    use_container_width=True, config={'displayModeBar': False}, key=f"gauge_comfort_{bid}"
                )
            
            with c3:
                st.plotly_chart(
                    render_gauge(curr.get('b_indoor_aqi', 50), "Indoor AQI", 0, 150, "#f59e0b"),
                    use_container_width=True, config={'displayModeBar': False}, key=f"gauge_aqi_{bid}"
                )
            
            with c4:
                st.plotly_chart(
                    render_gauge(curr.get('elec_power_factor', 0.95) * 100, "Power Factor", 85, 100, "#8b5cf6"),
                    use_container_width=True, config={'displayModeBar': False}, key=f"gauge_pf_{bid}"
                )
            
            # Time Series Charts
            st.markdown("#### Real-Time Analytics")
            df = pd.DataFrame(hist)
            
            fig_power = make_subplots(
                rows=2, cols=2,
                subplot_titles=('Power Consumption', 'Temperature Profile', 'Occupancy Trends', 'Carbon Intensity'),
                vertical_spacing=0.15,
                horizontal_spacing=0.12
            )
            
            # Power Chart
            fig_power.add_trace(
                go.Scatter(
                    x=df['ui_time'], y=df['b_load_kw'],
                    name='Active Load',
                    fill='tozeroy',
                    line=dict(color='#3b82f6', width=2.5),
                    fillcolor='rgba(59, 130, 246, 0.2)'
                ),
                row=1, col=1
            )
            
            # Temperature Chart
            fig_power.add_trace(
                go.Scatter(
                    x=df['ui_time'], y=df['b_indoor_temp'],
                    name='Indoor',
                    line=dict(color='#f59e0b', width=2.5)
                ),
                row=1, col=2
            )
            fig_power.add_trace(
                go.Scatter(
                    x=df['ui_time'], y=df['hvac_outdoor_temp'],
                    name='Outdoor',
                    line=dict(color='#06b6d4', width=2, dash='dash')
                ),
                row=1, col=2
            )
            
            # Occupancy Chart
            fig_power.add_trace(
                go.Scatter(
                    x=df['ui_time'], y=df['b_occupancy'],
                    name='People',
                    fill='tozeroy',
                    line=dict(color='#8b5cf6', width=2.5),
                    fillcolor='rgba(139, 92, 246, 0.2)'
                ),
                row=2, col=1
            )
            
            # Carbon Chart
            fig_power.add_trace(
                go.Scatter(
                    x=df['ui_time'], y=df['grid_carbon_intensity'],
                    name='Grid Carbon',
                    line=dict(color='#ef4444', width=2.5)
                ),
                row=2, col=2
            )
            
            fig_power.update_layout(
                height=550,
                showlegend=True,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(30, 35, 50, 0.3)",
                font={'family': 'Inter', 'color': '#e4e7eb', 'size': 11},
                margin=dict(t=50, b=30, l=40, r=40),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.15,
                    xanchor="center",
                    x=0.5,
                    bgcolor="rgba(30, 35, 50, 0.5)"
                )
            )
            fig_power.update_xaxes(showgrid=False, color='#9ca3af', tickfont=dict(size=10))
            fig_power.update_yaxes(showgrid=True, gridcolor='rgba(156, 163, 175, 0.1)', color='#9ca3af', tickfont=dict(size=10))
            
            st.plotly_chart(fig_power, use_container_width=True, config={'displayModeBar': False}, key=f"chart_{bid}")
            
            # Detailed Metrics Sections
            st.markdown("#### Detailed System Telemetry")
            
            with st.expander("⚡ Electrical Grid & Power Quality", expanded=False):
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    render_metric_card("Reactive Power", f"{curr.get('elec_reactive_kvar', 0):.1f}", "kVAR", color="orange")
                    render_metric_card("Apparent Power", f"{curr.get('elec_apparent_kva', 0):.1f}", "kVA", color="purple")
                    render_metric_card("Grid Frequency", f"{curr.get('elec_frequency', 50):.2f}", "Hz", status="good", color="blue")
                
                with col2:
                    st.markdown("**Phase Voltages**")
                    cols = st.columns(3)
                    with cols[0]:
                        render_sensor_mini("L1 Voltage", curr.get('elec_volt_L1', 0), "V")
                    with cols[1]:
                        render_sensor_mini("L2 Voltage", curr.get('elec_volt_L2', 0), "V")
                    with cols[2]:
                        render_sensor_mini("L3 Voltage", curr.get('elec_volt_L3', 0), "V")
                    
                    st.markdown("**Phase Currents**")
                    cols = st.columns(3)
                    with cols[0]:
                        render_sensor_mini("L1 Current", curr.get('elec_amp_L1', 0), "A")
                    with cols[1]:
                        render_sensor_mini("L2 Current", curr.get('elec_amp_L2', 0), "A")
                    with cols[2]:
                        render_sensor_mini("L3 Current", curr.get('elec_amp_L3', 0), "A")
                    
                    st.markdown("**Power Quality Metrics**")
                    cols = st.columns(4)
                    with cols[0]:
                        render_sensor_mini("THD Current", curr.get('elec_thd_current', 0), "%")
                    with cols[1]:
                        render_sensor_mini("THD Voltage", curr.get('elec_thd_voltage', 0), "%")
                    with cols[2]:
                        render_sensor_mini("UPS Battery", curr.get('elec_ups_battery_pct', 0), "%")
                    with cols[3]:
                        render_sensor_mini("UPS Load", curr.get('elec_ups_load_pct', 0), "%")
            
            # 2. Indoor Environment Quality
            with st.expander("🌫️ Indoor Environmental Quality (IEQ)", expanded=False):
                col1, col2 = st.columns(2)
                
                with col1:
                    render_metric_card("CO2 Level", f"{curr.get('ieq_co2_ppm', 0)}", "ppm", color="orange")
                    render_metric_card("VOCs", f"{curr.get('ieq_voc_ppb', 0)}", "ppb", color="red")
                    render_metric_card("PM2.5", f"{curr.get('ieq_pm25_indoor', 0):.1f}", "µg/m³", color="orange")
                    render_metric_card("PM10", f"{curr.get('ieq_pm10_indoor', 0):.1f}", "µg/m³", color="orange")
                
                with col2:
                    st.markdown("**Comfort Metrics**")
                    cols = st.columns(3)
                    with cols[0]:
                        render_sensor_mini("Noise Level", curr.get('ieq_noise_db', 0), "dB")
                    with cols[1]:
                        render_sensor_mini("Light", curr.get('ieq_light_lux', 0), "lux")
                    with cols[2]:
                        render_sensor_mini("Humidity", curr.get('ieq_humidity_in', 0), "%")
                    
                    st.markdown("**Air Quality Sensors**")
                    cols = st.columns(3)
                    with cols[0]:
                        render_sensor_mini("Pressure", curr.get('ieq_pressure_pa', 0), "Pa")
                    with cols[1]:
                        render_sensor_mini("Radon", curr.get('ieq_radon_bqm3', 0), "Bq/m³")
                    with cols[2]:
                        render_sensor_mini("CO", curr.get('ieq_co_ppm', 0), "ppm")
                    
                    cols = st.columns(2)
                    with cols[0]:
                        render_sensor_mini("Formaldehyde", curr.get('ieq_formaldehyde_ppb', 0), "ppb")
                    with cols[1]:
                        render_sensor_mini("Indoor AQI", curr.get('b_indoor_aqi', 0), "")
            
            # 3. HVAC & Mechanical Systems
            with st.expander("⚙️ HVAC & Mechanical Systems", expanded=False):
                col1, col2 = st.columns(2)
                
                with col1:
                    render_metric_card("Fan Speed", f"{curr.get('hvac_fan_speed_rpm', 0)}", "RPM", color="blue")
                    render_metric_card("Chiller COP", f"{curr.get('hvac_chiller_efficiency_cop', 0):.2f}", "", status="excellent", color="green")
                    render_metric_card("Water Flow", f"{curr.get('water_flow_rate_lpm', 0):.1f}", "L/min", color="blue")
                    render_metric_card("Filter Health", f"{curr.get('hvac_filter_health', 0):.1f}", "%", status="good", color="green")
                
                with col2:
                    st.markdown("**Temperature Control**")
                    cols = st.columns(4)
                    with cols[0]:
                        render_sensor_mini("Supply Temp", curr.get('hvac_supply_temp', 0), "°C")
                    with cols[1]:
                        render_sensor_mini("Return Temp", curr.get('hvac_return_temp', 0), "°C")
                    with cols[2]:
                        render_sensor_mini("Boiler Temp", curr.get('boiler_temp_c', 0), "°C")
                    with cols[3]:
                        render_sensor_mini("Outdoor Temp", curr.get('hvac_outdoor_temp', 0), "°C")
                    
                    st.markdown("**System Pressures**")
                    cols = st.columns(4)
                    with cols[0]:
                        render_sensor_mini("Duct Pressure", curr.get('hvac_duct_pressure_pa', 0), "Pa")
                    with cols[1]:
                        render_sensor_mini("Water Pressure", curr.get('water_pressure_bar', 0), "bar")
                    with cols[2]:
                        render_sensor_mini("Steam Pressure", curr.get('steam_pressure_bar', 0), "bar")
                    with cols[3]:
                        render_sensor_mini("Vibration", curr.get('hvac_chiller_vibration', 0), "mm/s")
                    
                    st.markdown("**Water Systems**")
                    cols = st.columns(3)
                    with cols[0]:
                        render_sensor_mini("Supply Temp", curr.get('water_supply_temp', 0), "°C")
                    with cols[1]:
                        render_sensor_mini("Return Temp", curr.get('water_return_temp', 0), "°C")
                    with cols[2]:
                        render_sensor_mini("Consumption", curr.get('water_consumption_m3', 0), "m³")
            
            # 4. Energy Storage & Renewables
            with st.expander("🔋 Energy Storage & Renewables", expanded=False):
                col1, col2 = st.columns(2)
                
                with col1:
                    render_metric_card("PV Generation", f"{curr.get('pv_generation_kw', 0):.1f}", "kW", status="excellent", color="green")
                    render_metric_card("Battery SOC", f"{curr.get('battery_soc_pct', 0):.1f}", "%", color="blue")
                    render_metric_card("Grid Import", f"{curr.get('grid_import_kw', 0):.1f}", "kW", color="orange")
                    render_metric_card("Grid Export", f"{curr.get('grid_export_kw', 0):.1f}", "kW", color="green")
                
                with col2:
                    st.markdown("**Solar Performance**")
                    cols = st.columns(3)
                    with cols[0]:
                        render_sensor_mini("PV Efficiency", curr.get('pv_efficiency_pct', 0), "%")
                    with cols[1]:
                        render_sensor_mini("Battery Charge", curr.get('battery_charge_kw', 0), "kW")
                    with cols[2]:
                        render_sensor_mini("Wind Turbine", curr.get('wind_turbine_rpm', 0), "RPM")
                    
                    st.markdown("**UK Grid Mix**")
                    # Grid Mix Chart
                    fig_grid = go.Figure(data=[
                        go.Bar(
                            x=['Wind', 'Solar', 'Nuclear'],
                            y=[
                                curr.get('grid_uk_wind_pct', 0),
                                curr.get('grid_uk_solar_pct', 0),
                                curr.get('grid_uk_nuclear_pct', 0)
                            ],
                            marker_color=['#10b981', '#f59e0b', '#3b82f6'],
                            text=[
                                f"{curr.get('grid_uk_wind_pct', 0):.1f}%",
                                f"{curr.get('grid_uk_solar_pct', 0):.1f}%",
                                f"{curr.get('grid_uk_nuclear_pct', 0):.1f}%"
                            ],
                            textposition='outside',
                            textfont=dict(color='#e4e7eb', size=12)
                        )
                    ])
                    fig_grid.update_layout(
                        height=250,
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(30, 35, 50, 0.3)",
                        font={'family': 'Inter', 'color': '#e4e7eb'},
                        margin=dict(t=20, b=20, l=20, r=20),
                        showlegend=False,
                        yaxis=dict(
                            title="Percentage (%)",
                            showgrid=True,
                            gridcolor='rgba(156, 163, 175, 0.1)',
                            color='#9ca3af'
                        ),
                        xaxis=dict(color='#9ca3af')
                    )
                    st.plotly_chart(fig_grid, use_container_width=True, config={'displayModeBar': False}, key=f"grid_mix_{bid}")
            
            # 5. IT & Security Systems
            with st.expander("🛡️ Network & Security", expanded=False):
                st.markdown("**Network Performance**")
                cols = st.columns(4)
                with cols[0]:
                    render_sensor_mini("WiFi Devices", curr.get('net_wifi_devices', 0), "")
                with cols[1]:
                    render_sensor_mini("Latency", curr.get('net_iot_latency_ms', 0), "ms")
                with cols[2]:
                    render_sensor_mini("Bandwidth", curr.get('net_bandwidth_mbps', 0), "Mbps")
                with cols[3]:
                    render_sensor_mini("Packet Loss", curr.get('net_packet_loss_pct', 0), "%")
                
                st.markdown("**Server Infrastructure**")
                cols = st.columns(4)
                with cols[0]:
                    render_sensor_mini("Server Temp", curr.get('net_server_temp_c', 0), "°C")
                with cols[1]:
                    render_sensor_mini("CPU Usage", curr.get('net_server_cpu_pct', 0), "%")
                with cols[2]:
                    render_sensor_mini("RAM Usage", curr.get('net_server_ram_pct', 0), "%")
                with cols[3]:
                    render_sensor_mini("Cameras Active", curr.get('sec_camera_active', 0), "")
                
                st.markdown("**Security Systems**")
                cols = st.columns(4)
                with cols[0]:
                    render_sensor_mini("Door Access", curr.get('sec_door_access_count', 0), "")
                with cols[1]:
                    render_sensor_mini("Intrusion Alerts", curr.get('sec_intrusion_alerts', 0), "")
                with cols[2]:
                    render_sensor_mini("Badge Swipes", curr.get('sec_badge_swipes', 0), "")
                with cols[3]:
                    render_sensor_mini("Emergency Exits", curr.get('emergency_exit_clear', 1), "")
            
            # 6. Weather & External Conditions
            with st.expander("🌦️ Weather & External Factors", expanded=False):
                st.markdown("**Current Weather Conditions**")
                cols = st.columns(4)
                with cols[0]:
                    render_sensor_mini("Outdoor Temp", curr.get('hvac_outdoor_temp', 0), "°C")
                with cols[1]:
                    render_sensor_mini("Humidity", curr.get('weather_outdoor_humidity', 0), "%")
                with cols[2]:
                    render_sensor_mini("Wind Speed", curr.get('weather_wind_speed', 0), "m/s")
                with cols[3]:
                    render_sensor_mini("Cloud Cover", curr.get('weather_cloud_cover', 0), "%")
                
                st.markdown("**Derived Weather Metrics**")
                cols = st.columns(3)
                with cols[0]:
                    render_sensor_mini("Heat Index", curr.get('weather_heat_index', 0), "°C")
                with cols[1]:
                    render_sensor_mini("Wind Chill", curr.get('weather_wind_chill', 0), "°C")
                with cols[2]:
                    render_sensor_mini("Solar Radiation", curr.get('solar_radiation_Wm2', 0), "W/m²")
            
            # 7. Structural & Safety
            with st.expander("🏗️ Structural Health & Safety", expanded=False):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Structural Monitoring**")
                    cols = st.columns(3)
                    with cols[0]:
                        render_sensor_mini("Vibration", curr.get('struct_vibration_mmps', 0), "mm/s")
                    with cols[1]:
                        render_sensor_mini("Tilt", curr.get('struct_tilt_degrees', 0), "°")
                    with cols[2]:
                        render_sensor_mini("Elevator Trips", curr.get('elevator_trips', 0), "")
                
                with col2:
                    st.markdown("**Safety Systems**")
                    cols = st.columns(3)
                    with cols[0]:
                        fire_status = "🟢 NORMAL" if curr.get('fire_alarm_status', 0) == 0 else "🔴 ALARM"
                        render_sensor_mini("Fire Alarm", fire_status, "")
                    with cols[1]:
                        render_sensor_mini("Extinguisher P", curr.get('fire_extinguisher_pressure_bar', 0), "bar")
                    with cols[2]:
                        leak_status = "🟢 CLEAR" if curr.get('water_leak_sensors', 0) == 0 else "🔴 LEAK"
                        render_sensor_mini("Water Leak", leak_status, "")
                    
                    cols = st.columns(2)
                    with cols[0]:
                        render_sensor_mini("Gas Leak", curr.get('gas_leak_ppm', 0), "ppm")
                    with cols[1]:
                        exit_status = "✅ CLEAR" if curr.get('emergency_exit_clear', 1) == 1 else "⚠️ BLOCKED"
                        render_sensor_mini("Emergency Exits", exit_status, "")

# Alert Panel (Right Column)
with alert_col:
    st.markdown("### 🚨 Active Alerts")
    
    # Alert Summary
    critical_count = len([a for a in st.session_state.active_alerts if a['level'] == 'critical'])
    warning_count = len([a for a in st.session_state.active_alerts if a['level'] == 'warning'])
    info_count = len([a for a in st.session_state.active_alerts if a['level'] == 'info'])
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🔴 Critical", critical_count)
    with col2:
        st.metric("⚠️ Warning", warning_count)
    with col3:
        st.metric("ℹ️ Info", info_count)
    
    st.markdown("---")
    
    # Display Alerts
    if not st.session_state.active_alerts:
        st.markdown("""
        <div class="alert-container alert-info">
            <div style="text-align: center;">
                <div style="font-size: 24px; margin-bottom: 8px;">✅</div>
                <div style="font-weight: 600; color: #10b981;">All Systems Nominal</div>
                <div style="font-size: 12px; color: #9ca3af; margin-top: 4px;">No active alerts</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Sort alerts by priority
        level_priority = {'critical': 0, 'warning': 1, 'info': 2}
        sorted_alerts = sorted(
            st.session_state.active_alerts,
            key=lambda x: level_priority.get(x['level'], 999)
        )
        
        # Display up to 15 most recent alerts
        for alert in sorted_alerts[:15]:
            level_class = f"alert-{alert['level']}"
            icon_map = {
                'critical': '🔴',
                'warning': '⚠️',
                'info': 'ℹ️'
            }
            icon = icon_map.get(alert['level'], '•')
            
            st.markdown(f"""
            <div class="alert-container {level_class}">
                <div style="display: flex; align-items: start; gap: 12px;">
                    <div style="font-size: 20px; line-height: 1;">{icon}</div>
                    <div style="flex: 1;">
                        <div style="font-size: 11px; color: #9ca3af; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px;">
                            {alert['building']} • {alert['metric']}
                        </div>
                        <div style="font-size: 14px; font-weight: 600; color: #ffffff; margin-bottom: 6px;">
                            {alert['message']}
                        </div>
                        <div style="font-size: 11px; color: #6b7280;">
                            {alert['timestamp'].strftime('%H:%M:%S')}
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
