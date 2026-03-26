# --- ฟังก์ชันจัดการ Node ---
def add_node(graph, nodes_meta, node_name, device_type):
    if node_name and node_name not in graph:
        graph[node_name] = {}
        nodes_meta[node_name] = device_type
        return True
    return False

def edit_node(graph, nodes_meta, old_name, new_name, new_device_type):
    if old_name in graph:
        # ถ้ามีการเปลี่ยนชื่อ
        if new_name and new_name != old_name and new_name not in graph:
            edges = graph.pop(old_name)
            graph[new_name] = edges
            # เปลี่ยนชื่อใน Node อื่นๆ
            for n in graph:
                if old_name in graph[n]:
                    cost = graph[n].pop(old_name)
                    graph[n][new_name] = cost
            # อัปเดต Meta
            nodes_meta.pop(old_name)
            nodes_meta[new_name] = new_device_type
            return True
        elif new_name == old_name:
            # เปลี่ยนแค่ชนิดอุปกรณ์
            nodes_meta[old_name] = new_device_type
            return True
    return False

def delete_node(graph, nodes_meta, node_name):
    if node_name in graph:
        for n in graph:
            if node_name in graph[n]:
                del graph[n][node_name]
        del graph[node_name]
        del nodes_meta[node_name]
        return True
    return False

# --- ฟังก์ชันจัดการ Link (เหมือนเดิม) ---
def add_edge(graph, node1, node2, cost):
    if node1 in graph and node2 in graph:
        graph[node1][node2] = cost
        graph[node2][node1] = cost
        return True
    return False

def edit_edge(graph, node1, node2, new_cost):
    if node1 in graph and node2 in graph[node1]:
        graph[node1][node2] = new_cost
        graph[node2][node1] = new_cost
        return True
    return False

def delete_edge(graph, node1, node2):
    if node1 in graph and node2 in graph[node1]:
        del graph[node1][node2]
        del graph[node2][node1]
        return True
    return False