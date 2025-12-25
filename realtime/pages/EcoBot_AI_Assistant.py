import streamlit as st
import requests
from datetime import datetime

# --- 1. PAGE CONFIG ---
st.set_page_config(
    page_title="EcoBot AI Assistant | EcoTwin Enterprise",
    layout="wide",
    page_icon="🤖",
    initial_sidebar_state="expanded"
)

# --- 2. PROFESSIONAL THEME (MATCHING DASHBOARD) ---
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
    
    /* Chat Container */
    .chat-container {
        background: linear-gradient(135deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0.02) 100%);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 24px rgba(0,0,0,0.4);
        margin: 16px 0;
        min-height: 600px;
    }
    
    /* Chat Messages */
    .stChatMessage {
        background: transparent !important;
        padding: 12px 0 !important;
    }
    
    [data-testid="stChatMessageContent"] {
        background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(37, 99, 235, 0.05) 100%) !important;
        border: 1px solid rgba(59, 130, 246, 0.2) !important;
        border-radius: 12px !important;
        padding: 16px 20px !important;
        color: #e4e7eb !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2) !important;
        backdrop-filter: blur(10px) !important;
    }
    
    /* User Message Style */
    div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-user"]) [data-testid="stChatMessageContent"] {
        background: linear-gradient(135deg, rgba(139, 92, 246, 0.15) 0%, rgba(124, 58, 237, 0.08) 100%) !important;
        border-color: rgba(139, 92, 246, 0.3) !important;
        margin-left: 40px;
    }
    
    /* Assistant Message Style */
    div[data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-assistant"]) [data-testid="stChatMessageContent"] {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.12) 0%, rgba(5, 150, 105, 0.06) 100%) !important;
        border-color: rgba(16, 185, 129, 0.25) !important;
        margin-right: 40px;
    }
    
    /* Chat Input */
    .stChatInput {
        border-radius: 12px;
        overflow: hidden;
    }
    
    .stChatInput textarea {
        background: linear-gradient(135deg, rgba(30, 35, 50, 0.9) 0%, rgba(20, 25, 40, 0.9) 100%) !important;
        color: #e4e7eb !important;
        border: 1px solid rgba(59, 130, 246, 0.3) !important;
        border-radius: 12px !important;
        padding: 16px !important;
        font-size: 15px !important;
        line-height: 1.5 !important;
    }
    
    .stChatInput textarea:focus {
        border-color: rgba(59, 130, 246, 0.6) !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
    }
    
    /* Settings Card */
    .settings-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.08) 0%, rgba(255,255,255,0.04) 100%);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
        margin-bottom: 16px;
    }
    
    .settings-title {
        font-size: 14px;
        font-weight: 600;
        color: #9ca3af;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 12px;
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
    
    .info-badge-title {
        font-weight: 600;
        color: #3b82f6;
        margin-bottom: 4px;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    
    /* Status Indicator */
    .status-indicator {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(16, 185, 129, 0.15);
        border: 1px solid rgba(16, 185, 129, 0.3);
        border-radius: 20px;
        padding: 6px 14px;
        font-size: 12px;
        font-weight: 600;
        color: #10b981;
        margin: 8px 0;
    }
    
    .status-dot {
        width: 8px;
        height: 8px;
        background: #10b981;
        border-radius: 50%;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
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
    
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        color: #e4e7eb;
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
    
    /* Select Box */
    .stSelectbox > div > div {
        background: rgba(30, 35, 50, 0.8);
        border-color: rgba(255, 255, 255, 0.1);
        color: #e4e7eb;
    }
    
    /* Radio Buttons */
    .stRadio > div {
        background: rgba(30, 35, 50, 0.4);
        border-radius: 8px;
        padding: 12px;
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
    
    /* Thinking Animation */
    .thinking-dots {
        display: inline-flex;
        gap: 4px;
    }
    
    .thinking-dots span {
        width: 8px;
        height: 8px;
        background: #3b82f6;
        border-radius: 50%;
        animation: bounce 1.4s infinite ease-in-out both;
    }
    
    .thinking-dots span:nth-child(1) {
        animation-delay: -0.32s;
    }
    
    .thinking-dots span:nth-child(2) {
        animation-delay: -0.16s;
    }
    
    @keyframes bounce {
        0%, 80%, 100% {
            transform: scale(0);
        }
        40% {
            transform: scale(1);
        }
    }
    
    /* Prompt Suggestions */
    .prompt-suggestion {
        background: rgba(30, 35, 50, 0.6);
        border: 1px solid rgba(59, 130, 246, 0.3);
        border-radius: 8px;
        padding: 10px 14px;
        margin: 6px 0;
        cursor: pointer;
        transition: all 0.2s ease;
        font-size: 13px;
        color: #e4e7eb;
    }
    
    .prompt-suggestion:hover {
        background: rgba(59, 130, 246, 0.15);
        border-color: rgba(59, 130, 246, 0.5);
        transform: translateX(4px);
    }
</style>
""", unsafe_allow_html=True)

# --- 3. INITIALIZE SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = []

if "ai_model_ready" not in st.session_state:
    st.session_state.ai_model_ready = True

# --- 4. SIDEBAR CONFIGURATION ---
with st.sidebar:
    st.markdown("## 🤖 AI Configuration")
    
    # Status Indicator
    st.markdown("""
    <div class="status-indicator">
        <div class="status-dot"></div>
        <span>AI MODEL ACTIVE</span>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Model Info
    st.markdown("""
    <div class="info-badge">
        <div class="info-badge-title">
            <span>🧠</span> Model Information
        </div>
        Powered by Gemini-Pro 1.5 with real-time telemetry analysis and historical pattern recognition.
    </div>
    """, unsafe_allow_html=True)
    
    # --- HELPER FUNCTION FOR CONTEXT SWITCHING ---
    def on_context_change():
        """Clears chat history when building or mode changes."""
        st.session_state.messages = []
        st.toast(f"Context updated to {st.session_state.ai_building}", icon="🔄")
    # ---------------------------------------------

    st.markdown("---")
    
    # Context Settings
    st.markdown("### 📍 Context Settings")
    
    buildings = ["Building-A-HQ", "Building-B-Lab", "Building-C-Warehouse"]
    
    # 1. Building Selector (With Callback)
    target_building = st.selectbox(
        "Target Building",
        buildings,
        key="ai_building",
        help="Select which building to analyze",
        on_change=on_context_change 
    )
    
    # 2. Data Mode Selector (With Callback)
    data_mode = st.radio(
        "Data Source",
        ["Live Data (Redis)", "Historical Analysis (MongoDB)"],
        key="ai_mode",
        help="Choose between real-time or historical data",
        on_change=on_context_change
    )
    
    # 3. Time Frame Slider (Conditional & With Callback)
    hours_lookback = 4 # Default value
    if "Historical" in data_mode:
        hours_lookback = st.slider(
            "Lookback Window (Hours)",
            min_value=1,
            max_value=24,
            value=4,
            help="Hours of historical data to analyze",
            key="ai_lookback",
            on_change=on_context_change # CRITICAL: Reset chat if time range changes
        )
        st.caption(f"📊 Analyzing last {hours_lookback} hours")
    
    st.markdown("---")
    
    # Suggested Prompts
    st.markdown("### 💡 Suggested Prompts")
    
    suggestions = [
        "Analyze current energy consumption",
        "Check for temperature anomalies",
        "Compare efficiency across buildings",
        "Identify equipment health issues",
        "Recommend energy savings",
        "Check air quality status"
    ]
    
    for suggestion in suggestions:
        if st.button(f"💬 {suggestion}", key=f"suggest_{suggestion}", use_container_width=True):
            st.session_state.pending_prompt = suggestion
    
    st.markdown("---")
    
    # Clear Chat Button
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    
    # Navigation
    st.markdown("### 🔙 Navigation")
    st.page_link("web_dashboard.py", label="Main Dashboard", icon="🏢")
    st.page_link("pages/Billing_and_Reports.py", label="Billing & Reports", icon="🧾")

# --- 5. MAIN CHAT INTERFACE ---
st.title("🤖 EcoBot AI Assistant")
st.caption("Intelligent Facility Management • Real-Time Analysis • Predictive Insights")

# Context Badge
context_color = "#3b82f6" if "Live" in data_mode else "#8b5cf6"
time_badge = "NOW" if "Live" in data_mode else f"-{hours_lookback}h"

st.markdown(f"""
<div style="display: flex; gap: 12px; margin: 16px 0;">
    <span style="background: rgba(59, 130, 246, 0.15); border: 1px solid rgba(59, 130, 246, 0.3); 
                 padding: 6px 12px; border-radius: 6px; font-size: 12px; font-weight: 600; color: {context_color};">
        📍 {target_building}
    </span>
    <span style="background: rgba(139, 92, 246, 0.15); border: 1px solid rgba(139, 92, 246, 0.3); 
                 padding: 6px 12px; border-radius: 6px; font-size: 12px; font-weight: 600; color: #8b5cf6;">
        {data_mode}
    </span>
    <span style="background: rgba(16, 185, 129, 0.15); border: 1px solid rgba(16, 185, 129, 0.3); 
                 padding: 6px 12px; border-radius: 6px; font-size: 12px; font-weight: 600; color: #10b981;">
        🕒 {time_badge}
    </span>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# Welcome Message
if len(st.session_state.messages) == 0:
    st.markdown("""
    <div class="info-badge">
        <div class="info-badge-title">
            <span>👋</span> Welcome to EcoBot AI
        </div>
        I'm your intelligent facility assistant. Ask me about:
        <ul style="margin: 8px 0 0 0; padding-left: 20px;">
            <li>Energy consumption patterns and anomalies</li>
            <li>HVAC efficiency and optimization opportunities</li>
            <li>Indoor air quality and comfort metrics</li>
            <li>Equipment health and maintenance predictions</li>
            <li>Cost savings and sustainability recommendations</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

# Chat History Display
for message in st.session_state.messages:
    avatar = "👤" if message["role"] == "user" else "🤖"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# Handle Pending Prompt from Sidebar
if "pending_prompt" in st.session_state:
    prompt = st.session_state.pending_prompt
    del st.session_state.pending_prompt
    
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)
    
    # Generate assistant response
    with st.chat_message("assistant", avatar="🤖"):
        message_placeholder = st.empty()
        message_placeholder.markdown("""
        <div style="display: flex; align-items: center; gap: 8px;">
            <div class="thinking-dots">
                <span></span>
                <span></span>
                <span></span>
            </div>
            <span style="color: #9ca3af;">Analyzing telemetry data...</span>
        </div>
        """, unsafe_allow_html=True)
        
        ai_answer = "⚠️ AI Service Unavailable"
        
        try:
            payload = {
                "query": prompt,
                "context_type": "live" if "Live" in data_mode else "history",
                "building_id": target_building,
                "time_range_hours": hours_lookback
            }
            
            response = requests.post("http://ai-service:8000/ask", json=payload, timeout=30)
            
            if response.status_code == 200:
                ai_answer = response.json().get("answer", "No answer provided.")
            else:
                ai_answer = f"""
                <div style="background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); 
                            border-radius: 8px; padding: 12px; color: #ef4444;">
                    <strong>⚠️ Service Error</strong><br>
                    Status Code: {response.status_code}<br>
                    <small>{response.text[:100]}</small>
                </div>
                """
        
        except requests.exceptions.Timeout:
            ai_answer = """
            <div style="background: rgba(245, 158, 11, 0.1); border: 1px solid rgba(245, 158, 11, 0.3); 
                        border-radius: 8px; padding: 12px; color: #f59e0b;">
                <strong>⏱️ Request Timeout</strong><br>
                The AI service took too long to respond. Please try again.
            </div>
            """
        except Exception as e:
            ai_answer = f"""
            <div style="background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); 
                        border-radius: 8px; padding: 12px; color: #ef4444;">
                <strong>❌ Connection Error</strong><br>
                {str(e)}
            </div>
            """
        
        message_placeholder.markdown(ai_answer, unsafe_allow_html=True)
        st.session_state.messages.append({"role": "assistant", "content": ai_answer})
    
    st.rerun()

# Chat Input
if prompt := st.chat_input("💬 Ask about energy, efficiency, or system health...", key="chat_input"):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)
    
    # Generate assistant response
    with st.chat_message("assistant", avatar="🤖"):
        message_placeholder = st.empty()
        message_placeholder.markdown("""
        <div style="display: flex; align-items: center; gap: 8px;">
            <div class="thinking-dots">
                <span></span>
                <span></span>
                <span></span>
            </div>
            <span style="color: #9ca3af;">Analyzing telemetry data...</span>
        </div>
        """, unsafe_allow_html=True)
        
        ai_answer = "⚠️ AI Service Unavailable"
        
        try:
            payload = {
                "query": prompt,
                "context_type": "live" if "Live" in data_mode else "history",
                "building_id": target_building,
                "time_range_hours": hours_lookback
            }
            
            response = requests.post("http://ai-service:8000/ask", json=payload, timeout=30)
            
            if response.status_code == 200:
                ai_answer = response.json().get("answer", "No answer provided.")
            else:
                ai_answer = f"""
                <div style="background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); 
                            border-radius: 8px; padding: 12px; color: #ef4444;">
                    <strong>⚠️ Service Error</strong><br>
                    Status Code: {response.status_code}<br>
                    <small>{response.text[:100]}</small>
                </div>
                """
        
        except requests.exceptions.Timeout:
            ai_answer = """
            <div style="background: rgba(245, 158, 11, 0.1); border: 1px solid rgba(245, 158, 11, 0.3); 
                        border-radius: 8px; padding: 12px; color: #f59e0b;">
                <strong>⏱️ Request Timeout</strong><br>
                The AI service took too long to respond. Please try again.
            </div>
            """
        except Exception as e:
            ai_answer = f"""
            <div style="background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); 
                        border-radius: 8px; padding: 12px; color: #ef4444;">
                <strong>❌ Connection Error</strong><br>
                {str(e)}
            </div>
            """
        
        message_placeholder.markdown(ai_answer, unsafe_allow_html=True)
        st.session_state.messages.append({"role": "assistant", "content": ai_answer})
    
    st.rerun()

# Footer Info
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #6b7280; font-size: 12px; padding: 20px 0;">
    <strong>EcoBot AI Assistant</strong> • Powered by Gemini-Pro 1.5 • Real-time Telemetry Analysis<br>
    <small>© 2024 EcoTwin Enterprise • All Rights Reserved</small>
</div>
""", unsafe_allow_html=True)