import { Handle, Position } from '@xyflow/react';
import '../App.css';

interface ReverbNodeData {
  id: string;
  roomSize: number;
  damping: number;
}

export default function ReverbNode({ data }: { data: ReverbNodeData }) {
  return (
    <div className="node">
      <div className="node__header">Reverb</div>
      <div className="node__body">
        <div className="node__info">{data.id}</div>
        <div className="node__info">Room: {data.roomSize}</div>
        <div className="node__info">Damping: {data.damping}</div>
      </div>
      <div className="node__poti-row">
        <span className="node__poti-label">RoomSize</span>
        <span className="node__poti-label">Damping</span>
      </div>
      <Handle type="target" position={Position.Left} />
      <Handle type="source" position={Position.Right} />
      <Handle type="target" id="PotiAdapter_RoomSize" position={Position.Bottom}
      style={{ left: '30%' }}
        isValidConnection={(c) => c.sourceHandle === 'PotiConnector'} />
      <Handle type="target" id="PotiAdapter_Damping" position={Position.Bottom}
      style={{ left: '70%' }}
        isValidConnection={(c) => c.sourceHandle === 'PotiConnector'} />
    </div>
  );
}
