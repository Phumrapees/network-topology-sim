import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
import time
import os
import hashlib
from core.graph import *
from core.algorithms import concurrent_routing_simulate, get_routing_table
from utils.helpers import get_device_types, ICON_DIR

DEVICE_TYPES = get_device_types()

def get_dynamic_color(type_name):
    hash_object = hashlib.md5(type_name.encode())
    return f"#{hash_object.hexdigest()[:6]}"

def draw_network_graph(graph_data, nodes_meta, active_nodes=None):
    if active_nodes is None:
        active_nodes = {} # {node: [pkt_id1, pkt_id2]}
        
    G, _, _ = get_routing_table(graph_data)
    if len(G.nodes) == 0: return None
        
    fig, ax = plt.subplots(figsize=(8, 6))
    pos = nx.spring_layout(G, seed=42)
    
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color='#4A4A4A', width=2)
    labels = nx.get_edge_attributes(G, 'weight')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=labels, ax=ax, font_color='#0066CC')
    
    color_map = {'router': '#FF6B6B', 'switch': '#4ECDC4', 'pc': '#45B7D1', 'server': '#9B59B6'}
    
    for node in G.nodes():
        n_type = nodes_meta.get(node, 'pc')
        
        # เช็คว่าโหนดนี้มี Packet มารอหรือวิ่งผ่านหรือไม่
        packets_here = active_nodes.get(node, [])
        is_active = len(packets_here) > 0
        img_path = None
        
        for ext in ['.png', '.jpg', '.jpeg']:
            temp_path = os.path.join(ICON_DIR, f"{n_type}{ext}")
            if os.path.exists(temp_path):
                img_path = temp_path
                break
                
        if img_path:
            try:
                img = mpimg.imread(img_path)
                zoom_lvl = 0.35 if is_active else 0.20
                
                # เปลี่ยนกรอบเป็นสีแดงถ้ากำลังมีข้อมูลเข้าคิวอยู่
                edge_color = '#FF3366' if is_active else 'none'
                imagebox = OffsetImage(img, zoom=zoom_lvl)
                ab = AnnotationBbox(imagebox, pos[node], frameon=is_active, bboxprops=dict(edgecolor=edge_color, lw=3))
                ax.add_artist(ab)
                ax.text(pos[node][0], pos[node][1]-0.25, s=node, horizontalalignment='center', fontweight='bold', fontsize=10)
            except Exception:
                img_path = None
        
        if not img_path:
            default_color = get_dynamic_color(n_type)
            node_color = '#FF3366' if is_active else color_map.get(n_type, default_color)
            ax.plot(pos[node][0], pos[node][1], marker='o', markersize=35 if is_active else 25, color=node_color)
            ax.text(pos[node][0], pos[node][1], s=node, horizontalalignment='center', verticalalignment='center', color='white', fontweight='bold')

        # 🌟 โชว์ป้ายกำกับด้านบนโหนดว่าตอนนี้มี Packet อะไรมารออยู่บ้าง!
        if is_active:
            pkt_str = ",".join(map(str, packets_here))
            ax.text(pos[node][0], pos[node][1]+0.2, s=f"Pkt[{pkt_str}]", color='red', fontweight='bold', fontsize=11, ha='center', bbox=dict(facecolor='white', edgecolor='red', boxstyle='round,pad=0.2', alpha=0.9))

    ax.set_xlim([min([p[0] for p in pos.values()])-0.25, max([p[0] for p in pos.values()])+0.25])
    ax.set_ylim([min([p[1] for p in pos.values()])-0.3, max([p[1] for p in pos.values()])+0.3])
    ax.axis('off')
    return fig

# ส่วน Node & Link Management เหมือนเดิมทั้งหมดครับ
def render_node_management():
    #st.info(f"📁 ดึงรูปภาพไอคอนจาก: `{ICON_DIR}`")
    nodes_list = list(st.session_state.graph.keys())
    with st.expander("➕ Add Device", expanded=True):
        col1, col2 = st.columns(2)
        new_node = col1.text_input("Device Name:")
        device_type = col2.selectbox("Device Type:", DEVICE_TYPES)
        if st.button("Add Device"):
            if add_node(st.session_state.graph, st.session_state.nodes, new_node, device_type):
                st.success(f"Add '{new_node}' Successfully!")
                st.rerun()
            else:
                st.error("The name is empty, or this Device name already exists.")
                
    with st.expander("✏️ Device Edit/Change"):
        if nodes_list:
            node_to_edit = st.selectbox("Device:", nodes_list, key="edit_n")
            curr_type = st.session_state.nodes.get(node_to_edit, 'pc')
            e_col1, e_col2 = st.columns(2)
            edited_node_name = e_col1.text_input("Name:", value=node_to_edit, key="new_n_name")
            default_index = DEVICE_TYPES.index(curr_type) if curr_type in DEVICE_TYPES else 0
            new_dev_type = e_col2.selectbox("Type:", DEVICE_TYPES, index=default_index)
            if st.button("Save"):
                if edit_node(st.session_state.graph, st.session_state.nodes, node_to_edit, edited_node_name, new_dev_type):
                    st.success("แก้ไขโหนดสำเร็จ!")
                    st.rerun()
                else:
                    st.error("ไม่สามารถแก้ไขได้")
                
    with st.expander("🗑️ Remove"):
        node_to_del = st.selectbox("Choose Device:", [""] + nodes_list, key="del_n")
        if st.button("Remove"):
            if delete_node(st.session_state.graph, st.session_state.nodes, node_to_del):
                st.success("Remove Device Successfully!")
                st.rerun()

def render_link_management():
    nodes_list = list(st.session_state.graph.keys())
    with st.expander("➕ Create Link", expanded=True):
        if len(nodes_list) >= 2:
            n_src = st.selectbox("Source:", nodes_list, key="add_l_1")
            n_dst = st.selectbox("Destination:", nodes_list, key="add_l_2")
            cost = st.number_input("Cost:", min_value=1, value=10, key="add_cost")
            if st.button("Create Link"):
                if n_src == n_dst:
                    st.warning("Cannot connect a device to itself.")
                else:
                    add_edge(st.session_state.graph, n_src, n_dst, cost)
                    st.success("สำเร็จ!")
                    st.rerun()
                    
    with st.expander("✏️ Edit/🗑️ Remove Link"):
        if len(nodes_list) >= 2:
            e_src = st.selectbox("Source:", nodes_list, key="edit_l_1")
            e_dst = st.selectbox("Destination:", nodes_list, key="edit_l_2")
            new_cost = st.number_input("Cost:", min_value=1, value=10, key="edit_cost")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Save link"):
                    if edit_edge(st.session_state.graph, e_src, e_dst, new_cost):
                        st.success("Save successful!")
                        st.rerun()
            with col2:
                if st.button("Remove link"):
                    if delete_edge(st.session_state.graph, e_src, e_dst):
                        st.success("Link removed successfully!")
                        st.rerun()

def render_topology_display(placeholder):
    fig = draw_network_graph(st.session_state.graph, st.session_state.nodes)
    if fig is not None:
        placeholder.pyplot(fig)
    else:
        placeholder.info("No devices in the network. Please add devices to display the topology.")

# 🌟 ปรับปรุง: จำลองหลาย Packet แบบขนาน
def render_simulation_panel(graph_placeholder, log_placeholder):
    nodes_list = list(st.session_state.graph.keys())
    
    if len(nodes_list) >= 2:
        col1, col2 = st.columns(2)
        start_node = col1.selectbox("Src:", nodes_list, key="sim_src")
        end_node = col2.selectbox("Dst:", nodes_list, key="sim_dst")
        
        # 1. กล่องรับ Packet ลงคิว
        if st.button("📥 Add Packet to Queue", use_container_width=True):
            if start_node == end_node:
                st.warning("Src and Dst are the same")
            else:
                pkt_id = len(st.session_state.sim_queue) + 1
                st.session_state.sim_queue.append({'id': pkt_id, 'src': start_node, 'dst': end_node})
                st.success(f"Added to queue (Packet #{pkt_id}): {start_node} ➡️ {end_node}")
                # หากมีการเพิ่มคิวใหม่ ให้รีเซ็ตวิดีโอที่เคยสร้างไว้
                st.session_state.sim_frames = []
                st.session_state.sim_current_frame = 0
                
        # 2. แสดงคิวที่รอส่ง และปุ่มคำนวณวิดีโอ (จะแสดงก็ต่อเมื่อยังไม่ได้กดสร้างวิดีโอ)
        if st.session_state.sim_queue and not st.session_state.sim_frames:
            st.markdown("### 📋 Packet Queue:")
            for task in st.session_state.sim_queue:
                st.write(f"**Packet #{task['id']}**: {task['src']} ➡️ {task['dst']}")
                
            if st.button("Generate Simulation", type="primary", use_container_width=True):
                # ==========================================
                # PRE-CALCULATION PHASE (คำนวณและเก็บลง Frame)
                # ==========================================
                st.session_state.sim_frames = []
                logs_accumulated = ["**--- Start simulation packet sending (Tick-based) ---**"]
                
                # 🌟 จุดที่แก้ไข: คำนวณหาตำแหน่งเริ่มต้นของทุก Packet ในคิว
                initial_active_nodes = {}
                for task in st.session_state.sim_queue:
                    src = task['src']
                    pkt_id = task['id']
                    if src not in initial_active_nodes:
                        initial_active_nodes[src] = []
                    initial_active_nodes[src].append(pkt_id)

                # บันทึก Frame ที่ 0 (จุดเริ่มต้น)
                st.session_state.sim_frames.append({
                    "tick": 0,
                    "active_nodes": initial_active_nodes, # <--- เปลี่ยนจาก {} เป็น initial_active_nodes
                    "logs": logs_accumulated.copy()
                })
                
                # รัน Simulator เพื่อสร้างฉาก
                for step in concurrent_routing_simulate(st.session_state.graph, st.session_state.sim_queue):
                    tick, movements, node_queues, arrived = step["tick"], step["movements"], step["node_queues"], step["arrived"]
                    tick_log = f"⏱️ **Tick {tick}:** "
                    active_nodes_dict = {} 
                    
                    if movements:
                        for pkt_id, f_node, t_node in movements:
                            tick_log += f"<br>&nbsp;&nbsp;📡 Pkt #{pkt_id} Moved from {f_node} ➡️ **{t_node}**"
                            if t_node not in active_nodes_dict: active_nodes_dict[t_node] = []
                            active_nodes_dict[t_node].append(pkt_id)
                            
                    if arrived:
                        for a in arrived: tick_log += f"<br>&nbsp;&nbsp;✅ **(Pkt #{a} To destination successfully!)**"
                        
                    waiting = []
                    for node, q in node_queues.items():
                        if q:
                            waiting.append(f"{node} (Waiting: {q})")
                            if node not in active_nodes_dict: active_nodes_dict[node] = []
                            active_nodes_dict[node].extend(q)
                            active_nodes_dict[node] = list(set(active_nodes_dict[node]))
                            
                    if waiting: tick_log += f"<br>&nbsp;&nbsp;🚦 **Packet Queue:** {', '.join(waiting)}"
                        
                    logs_accumulated.append(tick_log)
                    
                    # บันทึกสถานะของ Tick นี้เป็น 1 Frame
                    st.session_state.sim_frames.append({
                        "tick": tick,
                        "active_nodes": active_nodes_dict.copy(),
                        "logs": logs_accumulated.copy()
                    })
                    tick, movements, node_queues, arrived = step["tick"], step["movements"], step["node_queues"], step["arrived"]
                    
                # บันทึก Frame สุดท้าย (จบการทำงาน)
                logs_accumulated.append("🎉 **End of simulation!**")
                st.session_state.sim_frames.append({
                    "tick": "End",
                    "active_nodes": {},
                    "logs": logs_accumulated.copy()
                })
                
                st.session_state.sim_current_frame = 0
                st.rerun() # สั่งรีเฟรชเพื่อแสดง Video Player
                
        # 3. แสดง VIDEO PLAYER CONTROLS (จะแสดงก็ต่อเมื่อมี Frame ให้เล่นแล้ว)
        if st.session_state.sim_frames:
            st.markdown("---")
            st.markdown("### 🎬 Control Playback (Timeline)")
            max_frame = len(st.session_state.sim_frames) - 1
            
            # สไลเดอร์เลื่อนฉาก
            selected_frame = st.slider("Scroll to view frames:", 0, max_frame, st.session_state.sim_current_frame)
            st.session_state.sim_current_frame = selected_frame
            
            # ปุ่มควบคุม
            col_b1, col_b2, col_b3, col_b4, col_b5 = st.columns(5)
            if col_b1.button("⏮️"):
                st.session_state.sim_current_frame = 0
                st.rerun()
            if col_b2.button("◀️"):
                if st.session_state.sim_current_frame > 0:
                    st.session_state.sim_current_frame -= 1
                    st.rerun()
            if col_b3.button("Play"):
                # ทำแอนิเมชันรันต่อเนื่องจาก Frame ปัจจุบันถึง Frame สุดท้าย
                for f in range(st.session_state.sim_current_frame, max_frame + 1):
                    data = st.session_state.sim_frames[f]
                    fig = draw_network_graph(st.session_state.graph, st.session_state.nodes, active_nodes=data["active_nodes"])
                    if fig: graph_placeholder.pyplot(fig)
                    log_placeholder.markdown("<br>".join(data["logs"]), unsafe_allow_html=True)
                    time.sleep(1.0)
                st.session_state.sim_current_frame = max_frame
                st.rerun()
            if col_b4.button("▶️"):
                if st.session_state.sim_current_frame < max_frame:
                    st.session_state.sim_current_frame += 1
                    st.rerun()
            if col_b5.button("⏭️"):
                st.session_state.sim_current_frame = max_frame
                st.rerun()
                
            # ==========================================
            # RENDER: วาดกราฟและ Log ตามฉากที่เลือกอยู่
            # ==========================================
            current_data = st.session_state.sim_frames[st.session_state.sim_current_frame]
            fig = draw_network_graph(st.session_state.graph, st.session_state.nodes, active_nodes=current_data["active_nodes"])
            if fig:
                graph_placeholder.pyplot(fig)
            log_placeholder.markdown("<br>".join(current_data["logs"]), unsafe_allow_html=True)
            
            st.markdown("---")
            if st.button("🛑 Clear and restart", type="primary", use_container_width=True):
                st.session_state.sim_queue.clear()
                st.session_state.sim_frames = []
                st.session_state.sim_current_frame = 0
                st.rerun()
                
    else:
        st.info("Please add at least 2 devices to simulate packet sending.")

def render_analysis_panel():
    st.subheader("Adjacency List")
    st.json(st.session_state.graph)
    st.subheader("Routing Table Summary")
    G, all_pairs, all_lengths = get_routing_table(st.session_state.graph)
    if all_pairs and len(G.nodes) > 1:
        try:
            selected_router = st.selectbox("Choose a device:", list(G.nodes))
            if selected_router:
                st.markdown(f"**Table best path for `{selected_router}`**")
                for dest in all_pairs[selected_router]:
                    if dest != selected_router:
                        path_str = ' -> '.join(all_pairs[selected_router][dest])
                        total_cost = all_lengths[selected_router][dest]
                        st.write(f"- To **{dest}** (Cost: {total_cost}) ➡️ {path_str}")
                        #st.write(f"{path_str} (Cost: {total_cost})")
        except Exception:
            st.write("The network may be disconnected")
    else:
        st.write("No routes available for calculation")