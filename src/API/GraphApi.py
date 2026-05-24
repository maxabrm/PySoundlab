import subprocess
import json
from fastapi import APIRouter
import Models.GraphModel as graph
from Core.Mapper.GraphMapper import GraphMapper
import Models.NodeModel as node
from Core.CodeGen.Generator import CodeGenerator

router = APIRouter()

@router.get("/boards")
def list_boards():
    try:
        result = subprocess.run(
            ["arduino-cli", "board", "list", "--format", "json"],
            capture_output=True, text=True, timeout=10
        )
    except FileNotFoundError:
        return {"arduino_cli_available": False, "boards": []}
    except subprocess.TimeoutExpired:
        return {"arduino_cli_available": True, "boards": [], "error": "Timeout"}

    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return {"arduino_cli_available": True, "boards": [], "error": result.stderr.strip()}

    boards = []
    for entry in data.get("detected_ports", []):
        port_info = entry.get("port", {})
        port      = port_info.get("address", "")
        protocol  = port_info.get("protocol_label", "")
        matching  = entry.get("matching_boards", [])

        is_usb = "usb" in port.lower() or "USB" in protocol
        if not matching and not is_usb:
            continue  # System-Ports (wlan-debug, Bluetooth etc.) überspringen

        if matching:
            for board in matching:
                boards.append({
                    "port": port,
                    "name": board.get("name", "Unknown"),
                    "fqbn": board.get("fqbn", ""),
                })
        else:
            boards.append({"port": port, "name": "Unbekannt", "fqbn": ""})

    return {"arduino_cli_available": True, "boards": boards}


@router.post("/validateGraph")
def validate_graph(graph: graph.GraphModel):
    mapped_graph = GraphMapper.map_graph_model_to_graph(graph)
    is_valid = mapped_graph.validateGraph()
    return {"valid": is_valid}

@router.post("/generateCode")
def generate_code(graph: graph.GraphModel):
    mapped_graph = GraphMapper.map_graph_model_to_graph(graph)
    code_generator = CodeGenerator(mapped_graph)
    code = code_generator.generate_code(mapped_graph)
    return {"code": code}


