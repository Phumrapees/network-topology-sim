from collections import deque
import networkx as nx

def get_routing_table(graph):
    """คำนวณ Dijkstra Algorithm เพื่อสร้าง Routing Table"""
    G = nx.Graph()
    for node, edges in graph.items():
        G.add_node(node)
        for neighbor, cost in edges.items():
            G.add_edge(node, neighbor, weight=cost)
            
    if len(G.nodes) > 1:
        all_pairs = dict(nx.all_pairs_dijkstra_path(G, weight='weight'))
        all_lengths = dict(nx.all_pairs_dijkstra_path_length(G, weight='weight'))
        return G, all_pairs, all_lengths
    
    return G, None, None

def concurrent_routing_simulate(graph, packets):
    """
    จำลองการส่งข้อมูลแบบขนาน (Concurrent) และมีระบบเข้าคิวที่ Node
    packets = [{'id': 1, 'src': 'A', 'dst': 'D'}, ...]
    """
    G, all_pairs, _ = get_routing_table(graph)
    
    paths = {}
    for p in packets:
        src, dst = p['src'], p['dst']
        if all_pairs and src in all_pairs and dst in all_pairs[src]:
            paths[p['id']] = all_pairs[src][dst]
        else:
            paths[p['id']] = None # Unreachable
            
    packet_pos = {p['id']: 0 for p in packets if paths[p['id']]}
    
    # 2.1 Traffic Control: สร้าง Queue จำลองประจำแต่ละอุปกรณ์ (Node)
    node_queues = {node: [] for node in graph.keys()}
    
    # เริ่มต้น (Tick 0): นำ Packet ทั้งหมดไปเข้าคิวที่โหนดต้นทาง
    # เรียงลำดับตาม ID เพื่อให้ Packet ที่สร้างก่อนได้เข้าคิวก่อน
    active_packets = 0
    for p in sorted(packets, key=lambda x: x['id']):
        pkt_id = p['id']
        if paths[pkt_id] and len(paths[pkt_id]) > 1:
            start_node = paths[pkt_id][0]
            node_queues[start_node].append(pkt_id)
            active_packets += 1
            
    tick = 0
    while active_packets > 0:
        tick += 1
        movements = []
        
        # Phase 1: ให้ทุกโหนดทำงานพร้อมกัน (โหนดละ 1 Packet)
        for node in list(node_queues.keys()):
            queue = node_queues[node]
            if queue:
                # FIFO: ดึง Packet ลำดับแรกสุดที่รออยู่ออกมาส่งต่อ
                pkt_id = queue.pop(0) 
                curr_idx = packet_pos[pkt_id]
                next_idx = curr_idx + 1
                next_node = paths[pkt_id][next_idx]
                
                movements.append((pkt_id, node, next_node))
                packet_pos[pkt_id] = next_idx
                
        # Phase 2: นำ Packet ไปเข้าคิวที่โหนดปลายทางของจังหวะนั้นๆ
        # หากชนกัน จะเรียงคิวตาม ID (สร้างก่อน เข้าคิวก่อน)
        movements.sort(key=lambda x: x[0])
        arrived_this_tick = []
        
        for pkt_id, from_node, to_node in movements:
            path = paths[pkt_id]
            if packet_pos[pkt_id] < len(path) - 1:
                # ยังไม่ถึงปลายทาง เอาไปเข้าคิวโหนดถัดไปรอรอบหน้า
                node_queues[to_node].append(pkt_id)
            else:
                # ถึงปลายทางแล้ว!
                active_packets -= 1
                arrived_this_tick.append(pkt_id)
                
        yield {
            "tick": tick,
            "movements": movements,
            "node_queues": {k: v.copy() for k, v in node_queues.items()},
            "arrived": arrived_this_tick,
            "unreachable": [p['id'] for p in packets if not paths[p['id']]]
        }