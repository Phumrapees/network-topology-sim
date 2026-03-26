import streamlit as st
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICON_DIR = os.path.join(BASE_DIR, "icon")
DATA_FILE = os.path.join(BASE_DIR, "network_topology.json")

def init_session_state():
    if 'nodes' not in st.session_state:
        st.session_state.nodes = {}
    if 'graph' not in st.session_state:
        st.session_state.graph = {}
    if 'sim_queue' not in st.session_state:
        st.session_state.sim_queue = []
        
    # 🌟 เพิ่มตัวแปรสำหรับระบบ Video Player
    if 'sim_frames' not in st.session_state:
        st.session_state.sim_frames = []
    if 'sim_current_frame' not in st.session_state:
        st.session_state.sim_current_frame = 0

def save_topology():
    data = {
        'nodes': st.session_state.nodes,
        'graph': st.session_state.graph
    }
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    return True

def load_topology():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            st.session_state.nodes = data.get('nodes', {})
            st.session_state.graph = data.get('graph', {})
        return True
    return False

def get_device_types():
    default_types = ['router', 'switch', 'pc', 'server']
    if not os.path.exists(ICON_DIR):
        try:
            os.makedirs(ICON_DIR)
        except Exception:
            pass
        return default_types
        
    valid_extensions = {'.png', '.jpg', '.jpeg'}
    device_types = []
    for filename in os.listdir(ICON_DIR):
        name, ext = os.path.splitext(filename)
        if ext.lower() in valid_extensions:
            device_types.append(name)
            
    if device_types:
        return sorted(device_types)
    return default_types