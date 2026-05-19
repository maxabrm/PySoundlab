import { Handle, Position } from '@xyflow/react';
import '../App.css';

interface DelayNodeData {
  id: string;
  delayTime: number;
  maxDelayTime: number;
}

export default function DelayNode({ data }: { data: DelayNodeData }) {
  return (
    <div className="node">
      <div className="node__header">Delay</div>
      <div className="node__body">
        <div className="node__info">{data.id}</div>
        <div className="node__info">Time: {data.delayTime} ms</div>
        <div className="node__info">Max: {data.maxDelayTime} ms</div>
      </div>
      <div className="node__poti-row">
        <span className="node__poti-label">Time</span>
      </div>
      <Handle type="target" position={Position.Left} />
      <Handle type="source" position={Position.Right} />
      <Handle type="target" id="PotiAdapter_DelayTime" position={Position.Bottom}
        isValidConnection={(c) => c.sourceHandle === 'PotiConnector'} />
    </div>
  );
}
