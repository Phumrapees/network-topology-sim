import streamlit as st
from utils.helpers import init_session_state
from ui.layout import render_app_layout

# 1. ตั้งค่าหน้าจอ Streamlit
st.set_page_config(page_title="Network Topology Simulator", layout="wide")
st.title("🌐 ระบบจำลองโครงสร้างเครือข่ายคอมพิวเตอร์")

# 2. เริ่มต้นระบบจัดการข้อมูล
init_session_state()

# 3. แสดงผล UI
render_app_layout()