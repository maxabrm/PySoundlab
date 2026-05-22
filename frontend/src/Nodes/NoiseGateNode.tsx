import { Handle, Position } from '@xyflow/react';
import '../App.css';

interface NoiseGateNodeData {
  id: string;
  threshold: number;
  attack: number;
  release: number;
  hysteresis: number;
}

export default function NoiseGateNode({ data }: { data: NoiseGateNodeData }) {
  return (
    <div className="node">
      <div className="node__header">Noise Gate</div>
      <div className="node__body">
        <div className="node__info">{data.id}</div>
        <div className="node__info">Threshold: {data.threshold} dBFS</div>
        <div className="node__info">Attack: {data.attack} s</div>
        <div className="node__info">Release: {data.release} s</div>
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
