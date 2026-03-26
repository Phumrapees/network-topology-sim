import streamlit as st
from utils.helpers import save_topology, load_topology
from ui.components import (
    render_node_management,
    render_link_management,
    render_simulation_panel,
    render_topology_display,
    render_analysis_panel
)

def render_app_layout():
    # แถบด้านข้าง (Sidebar) สำหรับจัดการไฟล์
    with st.sidebar:
        st.header("💾 จัดการไฟล์เครือข่าย")
        st.markdown("บันทึกหรือโหลดโครงสร้างที่คุณวาดไว้เพื่อใช้ในครั้งต่อไป")
        
        if st.button("💾 บันทึก Topology (Save)"):
            if save_topology():
                st.success("บันทึกข้อมูลลงไฟล์ สำเร็จ!")
                
        if st.button("📂 โหลด Topology (Load)"):
            if load_topology():
                st.success("โหลดข้อมูล สำเร็จ!")
                st.rerun()
                
        st.markdown("---")
        st.markdown("**คิวส่งข้อมูล (Queue):**")
        st.write(f"จำนวนคิวที่รอ: {len(st.session_state.sim_queue)}")

    # ==========================================
    # แบ่งหน้าจอเป็น 2 ฝั่ง (ซ้าย 60% : ขวา 40%)
    # ==========================================
    col_left, col_right = st.columns([3, 2], gap="large")
    
    # ---------------- ฝั่งซ้าย: แสดงผลกราฟ ----------------
    with col_left:
        st.subheader("🖥️ แผนผังเครือข่าย (Topology Display)")
        
        # สร้างพื้นที่ว่าง (Placeholder) ไว้รอรับการวาดกราฟและ Log
        graph_placeholder = st.empty()
        log_placeholder = st.empty()
        
        # วาดกราฟสถานะปัจจุบันทันทีเมื่อโหลดหน้า
        render_topology_display(graph_placeholder)

    # ---------------- ฝั่งขวา: เครื่องมือควบคุม ----------------
    with col_right:
        st.subheader("🛠️ ฟังก์ชันการทำงาน")
        
        # ใช้ Tabs ย่อยในฝั่งขวาเพื่อให้ดูเป็นระเบียบ ไม่ยาวจนเกินไป
        tab_manage, tab_sim, tab_analyze = st.tabs(["⚙️ จัดการเครือข่าย", "🚀 จำลองส่งข้อมูล", "📊 วิเคราะห์"])
        
        with tab_manage:
            render_node_management()
            st.divider()
            render_link_management()
            
        with tab_sim:
            # ส่ง Placeholder ของฝั่งซ้ายเข้าไป เพื่อให้จำลองภาพแบบข้ามคอลัมน์ได้
            render_simulation_panel(graph_placeholder, log_placeholder)
            
        with tab_analyze:
            render_analysis_panel()