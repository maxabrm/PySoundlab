import { Handle, Position } from '@xyflow/react';
import '../App.css';

interface CompressorNodeData {
  id: string;
  threshold: number;
  ratio: number;
  attack: number;
  release: number;
  gain: number;
}

export default function CompressorNode({ data }: { data: CompressorNodeData }) {
  return (
    <div className="node">
      <div className="node__header">Compressor</div>
      <div className="node__body">
        <div className="node__info">{data.id}</div>
        <div className="node__info">Threshold: {data.threshold} dBFS</div>
        <div className="node__info">Ratio: {data.ratio}:1</div>
        <div className="node__info">Attack: {data.attack} s</div>
        <div className="node__info">Release: {data.release} s</div>
        <div className="node__info">Makeup Gain: {data.gain} dB</div>
      </div>
      <div className="node__poti-row">
        <span className="node__poti-label">Threshold</span>
      </div>
      <Handle type="target" position={Position.Left} />
      <Handle type="source" position={Position.Right} />
      <Handle type="target" id="PotiAdapter_Threshold" position={Position.Bottom}
        isValidConnection={(c) => c.sourceHandle === 'PotiConnector'} />
    </div>
  );
}
