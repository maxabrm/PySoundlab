import { Handle, Position } from '@xyflow/react';
import '../App.css';

interface FilterNodeData {
  id: string;
  frequency: number;
  resonance: number;
}

export default function FilterNode({ data }: { data: FilterNodeData }) {
  return (
    <div className="node">
      <div className="node__header">Filter</div>
      <div className="node__body">
        <div className="node__info">{data.id}</div>
        <div className="node__info">Freq: {data.frequency} Hz</div>
      </div>
      <div className="node__poti-row">
        <span className="node__poti-label">Freq</span>
        <span className="node__poti-label">Res</span>
      </div>
      <Handle type="target" position={Position.Left} />
      <Handle type="source" position={Position.Right} />
      <Handle type="target" id="PotiAdapter_Frequency" position={Position.Bottom}
        style={{ left: '30%' }}
        isValidConnection={(c) => c.sourceHandle === 'PotiConnector'} />
      <Handle type="target" id="PotiAdapter_Resonance" position={Position.Bottom}
        style={{ left: '70%' }}
        isValidConnection={(c) => c.sourceHandle === 'PotiConnector'} />
    </div>
  );
}
