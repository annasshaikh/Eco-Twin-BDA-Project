import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Building Manager | EcoTwin", layout="wide", page_icon="👔")

# Styling
st.markdown("""
<style>
    .stApp { background: linear-gradient(135deg, #1a1f36 0%, #0f1419 100%); color: #e4e7eb; }
    h1 { color: #ffffff; }
    .stDataFrame { background-color: rgba(255, 255, 255, 0.05); }
</style>
""", unsafe_allow_html=True)

DATA_PATH = "data/building_dimensions.csv"

st.title("👔 Building Metadata Management")
st.markdown("Update static dimension data here. These details are **joined in real-time** with the Kafka telemetry stream.")

# 1. Load Data
if os.path.exists(DATA_PATH):
    df = pd.read_csv(DATA_PATH)
    
    # 2. Editable Interface
    st.subheader("Assign Managers & Update Metadata")
    edited_df = st.data_editor(
        df,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "manager_name": st.column_config.TextColumn("Facility Manager", help="Person responsible"),
            "geo_region": st.column_config.SelectboxColumn("Region", options=["US-East", "US-West", "UK-North", "EU-Central"]),
            "total_sq_ft": st.column_config.NumberColumn("Area (sq ft)", format="%d"),
        }
    )

    # 3. Save Mechanism
    if st.button("💾 Save Changes to System"):
        try:
            edited_df.to_csv(DATA_PATH, index=False)
            st.success("✅ Dimension table updated! Spark will pick up changes on next batch/restart.")
        except Exception as e:
            st.error(f"Error saving file: {e}")
else:
    st.error(f"Dimension file not found at {DATA_PATH}")