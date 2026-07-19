import { ReactFlow, useNodesState, useEdgesState, addEdge } from '@xyflow/react';
import type { Node, Edge, Connection } from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import './App.css';
import AudioInputNode from './Nodes/AudioInputNode';
import AudioOutputNode from './Nodes/AudioOutputNode';
import PotitNode from './Nodes/PotiNode';
import DelayNode from './Nodes/DelayNode';
import FilterNode from './Nodes/FilterNode';
import GainNode from './Nodes/GainNode';
import ReverbNode from './Nodes/ReverbNode';
import NoiseGateNode from './Nodes/NoiseGateNode';
import CompressorNode from './Nodes/CompressorNode';
import MixerNode from './Nodes/MixerNode';
import BoardDetector from './components/BoardDetector';
import type { Board } from './components/BoardDetector';
import { useState }  from 'react';
import { buildGraphPayload } from './utils/buildGraphPayload';

const nodeTypes = {
  AudioInput: AudioInputNode,
  AudioOutput: AudioOutputNode,
  Poti: PotitNode,
  Delay: DelayNode,
  Filter: FilterNode,
  Gain: GainNode,
  Reverb: ReverbNode,
  NoiseGate: NoiseGateNode,
  Compressor: CompressorNode,
  Mixer: MixerNode,
};

export default function App() {
  const [nodes, setNodes, onNodesChange] = useNodesState<Node>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);
  const [nodeCounters, setNodeCounters] = useState<Record<string, number>>({});
  const [generatedCode, setGeneratedCode] = useState('');
  const [copied, setCopied] = useState(false);
  const [selectedBoard, setSelectedBoard] = useState<Board | null>(null);
  const [uploadStatus, setUploadStatus] = useState<'idle' | 'uploading' | 'success' | 'error'>('idle');
  const [uploadOutput, setUploadOutput] = useState('');

  function copyCode() {
    if (!generatedCode) return;
    navigator.clipboard.writeText(generatedCode);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  async function uploadCode() {
    if (!generatedCode || !selectedBoard) return;
    setUploadStatus('uploading');
    setUploadOutput('');
    try {
      const res = await fetch('http://localhost:8000/graph/upload', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          code: generatedCode,
          port: selectedBoard.port,
          fqbn: selectedBoard.fqbn,
        }),
      });
      const data = await res.json();
      setUploadStatus(data.success ? 'success' : 'error');
      setUploadOutput(data.output ?? '');
    } catch (e) {
      setUploadStatus('error');
      setUploadOutput(`Verbindungsfehler: ${e}`);
    }
  }

  async function generateCode() {
    const payload = buildGraphPayload(nodes, edges);
    try {
      const res = await fetch('http://localhost:8000/graph/generateCode', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        const err = await res.text();
        console.error('Backend error:', res.status, err);
        setGeneratedCode(`Fehler ${res.status}: ${err}`);
        return;
      }
      const data = await res.json();
      setGeneratedCode(data.code ?? '');
    } catch (e) {
      console.error('Fetch failed:', e);
      setGeneratedCode(`Verbindungsfehler: ${e}`);
    }
  }

  function onConnect(connection: Connection) {
    setEdges((prev) => addEdge(connection, prev));
  }

  function onNodeClick(_: React.MouseEvent, node: Node) {
    setSelectedNode(node);
  }

  const selectInputs: Record<string, Record<string, string[]>> = {
    AudioInput: {
      inputSelect: ['AUDIO_INPUT_LINEIN', 'AUDIO_INPUT_MIC'],
    },
  };

  type ParamMeta = { min?: number; max?: number; step?: number; tooltip: string };
  const paramConfig: Record<string, Record<string, ParamMeta>> = {
    AudioInput:  { lineInLevel: { min: 0,     max: 15,    step: 1,    tooltip: '0–15 (0 = 3.12 V p-p, 15 = 0.24 V p-p)' } },
    AudioOutput: { volume:      { min: 0.0,   max: 1.0,   step: 0.01, tooltip: '0.0–1.0, empfohlen ≤ 0.8 (sonst Clipping)' } },
    Poti:        {
      resistance: { min: 0,    tooltip: 'Widerstand in Ω' },
      maxValue:   { min: 1, max: 4095, step: 1, tooltip: '1023 = 10-bit · 4095 = 12-bit ADC' },
    },
    Filter: {
      frequency: { min: 20,  max: 8823, step: 1,    tooltip: '20–8823 Hz bei 44.1 kHz (wird geclampt) Poti überschreibt den Wert' },
      resonance: { min: 0.7, max: 5.0,  step: 0.01, tooltip: '0.7–5.0 · > 0.707 boosted near cutoff Poti überschreibt den Wert' },
    },
    Gain: {
      gain: { min: 0.1, max: 10.0, step: 0.1, tooltip: 'Softclip-Stärke, typisch 1.0–10.0' },
    },
    Reverb: {
      roomSize: { min: 0.0, max: 1.0, step: 0.01, tooltip: '0.0–1.0 (0 = kleiner Raum, 1 = groß) Poti überschreibt den Wert' },
      damping:  { min: 0.0, max: 1.0, step: 0.01, tooltip: '0.0–1.0 Poti überschreibt den Wert' },
    },
    Delay: {
      delayTime:    { min: 0, max: 4000, step: 1, tooltip: '0–4000 ms (Teensy 4.x) Poti überschreibt den Wert' },
      maxDelayTime: { min: 0, max: 4000, step: 1, tooltip: '0–4000 ms · muss ≥ delayTime sein' },
    },
    NoiseGate: {
      threshold:  { min: -110.0, max: 0.0, step: 0.1,  tooltip: '-110–0 dBFS, Poti überschreibt den Wert' },
      attack:     { min: 0.03,   max: 4.0, step: 0.01,  tooltip: '0.03–4.0 s' },
      release:    { min: 0.03,   max: 4.0, step: 0.01,  tooltip: '0.03–4.0 s' },
      hysteresis: { min: 0.0,    max: 6.0, step: 0.1,   tooltip: '0.0–6.0 dB' },
    },
    Compressor: {
      threshold: { min: -110.0, max: 0.0,  step: 0.1,  tooltip: '-110–0 dBFS, Poti überschreibt den Wert' },
      ratio:     { min: 1.0,    max: 60.0, step: 0.1,  tooltip: '1.0–60.0 (x:1)' },
      attack:    { min: 0.03,   max: 4.0,  step: 0.01, tooltip: '0.03–4.0 s' },
      release:   { min: 0.03,   max: 4.0,  step: 0.01, tooltip: '0.03–4.0 s' },
      gain:      { min: -12.0,  max: 24.0, step: 0.1,  tooltip: '-12–24 dBFS (Makeup Gain)' },
    },
    Mixer: {
      gain0: { min: -32767, max: 32767, step: 0.01, tooltip: 'Kanal 0 · typisch 0.0–1.0' },
      gain1: { min: -32767, max: 32767, step: 0.01, tooltip: 'Kanal 1 · typisch 0.0–1.0' },
      gain2: { min: -32767, max: 32767, step: 0.01, tooltip: 'Kanal 2 · typisch 0.0–1.0' },
      gain3: { min: -32767, max: 32767, step: 0.01, tooltip: 'Kanal 3 · typisch 0.0–1.0' },
    },
  };

  const defaultData: Record<string, Record<string, unknown>> = {
    AudioInput:  { inputPin: 'A0', lineInLevel: 10, inputSelect: 'AUDIO_INPUT_LINEIN' },
    AudioOutput: { outputPin: 'A1', volume: 0.8 },
    Poti:        { inputPin: 'A0', resistance: 10000, maxValue: 1023 },
    Filter:      { frequency: 1000, resonance: 0.7 },
    Gain:        { gain: 1.0 },
    Reverb:      { roomSize: 0.3, damping: 0.5 },
    Delay:       { delayTime: 100, maxDelayTime: 500 },
    NoiseGate:   { threshold: -60, attack: 0.03, release: 0.3, hysteresis: 3.0 },
    Compressor:  { threshold: -20, ratio: 2.0, attack: 0.03, release: 0.1, gain: 0.0 },
    Mixer:       { gain0: 1.0, gain1: 1.0, gain2: 1.0, gain3: 1.0 },
  };

  function addNode(type: string) {
    const count = (nodeCounters[type] ?? 0) + 1;
    const id = `${type}${count}`;
    setNodeCounters((prev) => ({ ...prev, [type]: count }));
    setNodes((prev) => [...prev, {
      id,
      type,
      position: { x: 200, y: 200 },
      data: { id, ...defaultData[type] },
    }]);
  }

  function updateNodeData(key: string, value: string) {
    if (!selectedNode) return;
    setNodes((prev) => prev.map((n) =>
      n.id === selectedNode.id ? { ...n, data: { ...n.data, [key]: value } } : n
    ));
    setSelectedNode((prev) => prev ? { ...prev, data: { ...prev.data, [key]: value } } : null);
  }

  return (
    <div className="app">

      <div className="sidebar">
        <h3 className="panel-title">Nodes</h3>
        <button onClick={() => addNode('AudioInput')}>+ Audio Input</button>
        <button onClick={() => addNode('AudioOutput')}>+ Audio Output</button>
        <button onClick={() => addNode('Poti')}>+ Poti</button>
        <button onClick={() => addNode('Delay')}>+ Delay</button>
        <button onClick={() => addNode('Filter')}>+ Filter</button>
        <button onClick={() => addNode('Gain')}>+ Gain</button>
        <button onClick={() => addNode('Reverb')}>+ Reverb</button>
        <button onClick={() => addNode('NoiseGate')}>+ Noise Gate</button>
        <button onClick={() => addNode('Compressor')}>+ Compressor</button>
        <button onClick={() => addNode('Mixer')}>+ Mixer</button>
        <BoardDetector selectedBoard={selectedBoard} onSelectBoard={setSelectedBoard} />
      </div>

      <div className="canvas">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          onNodeClick={onNodeClick}
          nodeTypes={nodeTypes}
        />
      </div>
      <div className="right-panel">
        <div className="node-editor">
          <h3 className="panel-title">Node Editor</h3>
          {selectedNode ? (
            <div className="node-editor__fields">
              <p className="node-editor__type">{selectedNode.type}</p>
              {Object.entries(selectedNode.data).map(([key, value]) => {
                const options = selectInputs[selectedNode.type!]?.[key];
                const meta    = paramConfig[selectedNode.type!]?.[key];
                const numVal    = Number(value);
                const isInvalid = !isNaN(numVal) && (() => {
                  if (meta?.min !== undefined && numVal < meta.min) return true;
                  if (meta?.max !== undefined && numVal > meta.max) return true;
                  if (key === 'maxDelayTime') {
                    const delayTime = Number(selectedNode.data.delayTime ?? 0);
                    if (numVal < delayTime) return true;
                  }
                  return false;
                })();
                return (
                  <div key={key} className="node-editor__field">
                    <label className="node-editor__label">
                      {key}
                      {meta?.tooltip && (
                        <span className="node-editor__tooltip-anchor">ⓘ</span>
                      )}
                    </label>
                    {options ? (
                      <select
                        className="node-editor__input"
                        value={value as string}
                        onChange={(e) => updateNodeData(key, e.target.value)}
                      >
                        {options.map((opt) => (
                          <option key={opt} value={opt}>{opt}</option>
                        ))}
                      </select>
                    ) : (
                      <input
                        className={`node-editor__input${isInvalid ? ' node-editor__input--invalid' : ''}`}
                        type={typeof value === 'number' || meta ? 'number' : 'text'}
                        min={meta?.min}
                        max={meta?.max}
                        step={meta?.step}
                        value={value as string}
                        onChange={(e) => updateNodeData(key, e.target.value)}
                      />
                    )}
                    {meta?.tooltip && (
                      <span className="node-editor__tooltip-text">{meta.tooltip}</span>
                    )}
                  </div>
                );
              })}
            </div>
          ) : (
            <p className="node-editor__empty">Keine Node ausgewählt</p>
          )}
        </div>

        <div className="code-panel">
          <h3 className="panel-title">Code</h3>
          <button onClick={generateCode}>Code generieren</button>
          <button
            onClick={uploadCode}
            disabled={!generatedCode || !selectedBoard || uploadStatus === 'uploading'}
            title={!selectedBoard ? 'Zuerst ein Board auswählen' : undefined}
          >
            {uploadStatus === 'uploading'
              ? 'Wird hochgeladen...'
              : `Auf ${selectedBoard ? selectedBoard.name : 'Gerät'} hochladen`}
          </button>
          {uploadStatus === 'success' && (
            <p className="upload-status upload-status--success">Upload erfolgreich!</p>
          )}
          {uploadStatus === 'error' && (
            <p className="upload-status upload-status--error">Upload fehlgeschlagen: {uploadOutput}</p>
          )}
          <div className="code-display-wrapper">
            <button className="copy-btn" onClick={copyCode}>
              {copied ? '✓' : '⧉'}
            </button>
            <pre className="code-display">
              {generatedCode || '// Hier steht bald Code!'}
            </pre>
          </div>
        </div>

      </div>
    </div>
  );
}
