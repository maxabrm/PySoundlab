import subprocess
import json
import tempfile
from pathlib import Path
from fastapi import APIRouter
from pydantic import BaseModel
import Models.GraphModel as graph
from Core.Mapper.GraphMapper import GraphMapper
import Models.NodeModel as node
from Core.CodeGen.Generator import CodeGenerator

router = APIRouter()

SKETCH_NAME = "pysoundlab_sketch"


class UploadRequest(BaseModel):
    code: str
    port: str
    fqbn: str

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


@router.post("/upload")
def upload_code(upload: UploadRequest):
    if not upload.port or not upload.fqbn:
        return {"success": False, "stage": "validation", "output": "Port und FQBN werden benötigt."}
    if not upload.code.strip():
        return {"success": False, "stage": "validation", "output": "Es liegt kein generierter Code vor."}

    with tempfile.TemporaryDirectory() as tmp_dir:
        sketch_dir = Path(tmp_dir) / SKETCH_NAME
        sketch_dir.mkdir()
        (sketch_dir / f"{SKETCH_NAME}.ino").write_text(upload.code, encoding="utf-8")

        try:
            compile_result = subprocess.run(
                ["arduino-cli", "compile", "--fqbn", upload.fqbn, str(sketch_dir)],
                capture_output=True, text=True, timeout=120
            )
        except FileNotFoundError:
            return {"success": False, "stage": "compile", "output": "arduino-cli wurde nicht gefunden."}
        except subprocess.TimeoutExpired:
            return {"success": False, "stage": "compile", "output": "Timeout beim Kompilieren."}

        if compile_result.returncode != 0:
            return {"success": False, "stage": "compile", "output": compile_result.stdout + compile_result.stderr}

        try:
            upload_result = subprocess.run(
                ["arduino-cli", "upload", "-p", upload.port, "--fqbn", upload.fqbn, str(sketch_dir)],
                capture_output=True, text=True, timeout=60
            )
        except FileNotFoundError:
            return {"success": False, "stage": "upload", "output": "arduino-cli wurde nicht gefunden."}
        except subprocess.TimeoutExpired:
            return {"success": False, "stage": "upload", "output": "Timeout beim Hochladen."}

        if upload_result.returncode != 0:
            return {"success": False, "stage": "upload", "output": upload_result.stdout + upload_result.stderr}

        return {"success": True, "stage": "upload", "output": upload_result.stdout}


