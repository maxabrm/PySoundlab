import Core.Node.Nodes as nodes
import Core.Node.Node as node
from typing import List

class Connection:
    id: int
    node1: node.Node
    node2: node.Node
    source_channel: int
    dest_channel: int

    def __init__(self, id: int, node1: node.Node, node2: node.Node, source_channel: int = 0, dest_channel: int = 0) -> None:
        self.id = id
        self.node1 = node1
        self.node2 = node2
        self.source_channel = source_channel
        self.dest_channel = dest_channel

    def getConnectionCode(self) -> str:
        return f"AudioConnection patch_{self.id}({self.node1.id}, {self.source_channel}, {self.node2.id}, {self.dest_channel});\n"

class Graph:
    #variables
    nodes: List[node.Node] = []
    connections: List[Connection] = []

    #methods
    def __init__(self):
        self.nodes = []
        self.connections = []


    def addConnection(self, node1, node2, source_channel: int = 0, dest_channel: int = 0):
        connection = Connection(len(self.connections)+1, node1, node2, source_channel, dest_channel)
        self.connections.append(connection)

    def removeConnection(self, node1, node2):
        connection = next((conn for conn in self.connections if (conn.node1 == node1 and conn.node2 == node2) or (conn.node1 == node2 and conn.node2 == node1)), None)
        if connection:
            self.connections.remove(connection)

    def removeConnectionsOfNode(self, node):
        self.connections = [conn for conn in self.connections if node not in [conn.node1, conn.node2]]

    def addNode(self, node):
        self.nodes.append(node)

    def removeNode(self, node):
        self.nodes.remove(node)
        self.removeConnectionsOfNode(node)

    def removeNodeById(self, id):
        node_to_remove = next((node for node in self.nodes if node.id == id), None)
        if node_to_remove:
            self.removeNode(node_to_remove)

    def validateGraph(self) -> bool:
        for connection in self.connections:
            if connection.node1 not in self.nodes or connection.node2 not in self.nodes:
                return False
            if connection.node1 == connection.node2:
                return False
        if not any(isinstance(node, nodes.AudioOutput) for node in self.nodes):
            return False
        if not any(isinstance(node, nodes.AudioInput) for node in self.nodes):
            return False
        if any(isinstance(conn.node1, nodes.AudioOutput) for conn in self.connections):
            return False
        if any(isinstance(conn.node2, nodes.AudioInput) for conn in self.connections):
            return False
        return True

    def hasPoti(self, node) -> bool:
        if node.Potis is not None:
            return True
        else:
            return False
        
    def getInitCode(self):
        code = ""
        for i in range(len(self.nodes) - 1):  # Alle Nodes außer der letzten
            current_node = self.nodes[i]
            next_node = self.nodes[i + 1]
            code += f"AudioConnection patch_{i}({current_node.id}, 0, {next_node.id}, 0);\n"
        return code
    
    def getTotalAudioMemory(self) -> int:
        return max(sum(node.getAudioMemoryBlocks() for node in self.nodes), 12)
    
    #Mal prüfen ob man den Graph den Typ mitgeben kann über das Ausgewählte Board wenn der Loader implementiert its
    #Erstmal nur Teensy 4.0 
    def validateAudioMemory(self) -> bool:
        total_memory = self.getTotalAudioMemory()
        return total_memory <= 400 # Scwellwert für Teensy 4.0 nachdem es zu Problemen kommen könnte

    def sortByConnections(self):
        from collections import deque

        in_degree = {n: 0 for n in self.nodes}
        successors: dict = {n: [] for n in self.nodes}

        for conn in self.connections:
            successors[conn.node1].append(conn.node2)
            in_degree[conn.node2] += 1

        # AudioInput bekommt Priorität, AudioOutput landet automatisch zuletzt
        def start_priority(n):
            return 0 if isinstance(n, nodes.AudioInput) else 1

        queue = deque(sorted(
            [n for n in self.nodes if in_degree[n] == 0],
            key=start_priority
        ))

        sorted_nodes = []
        while queue:
            current = queue.popleft()
            sorted_nodes.append(current)
            for successor in successors[current]:
                in_degree[successor] -= 1
                if in_degree[successor] == 0:
                    queue.append(successor)

        if len(sorted_nodes) == len(self.nodes):
            self.nodes = sorted_nodes


        