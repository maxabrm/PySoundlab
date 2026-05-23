import { Handle, Position } from '@xyflow/react';
import '../App.css';

interface MixerNodeData {
  id: string;
  gain0: number;
  gain1: number;
  gain2: number;
  gain3: number;
}

export default function MixerNode({ data }: { data: MixerNodeData }) {
  const channelGains: [number, number][] = [
    [0, data.gain0],
    [1, data.gain1],
    [2, data.gain2],
    [3, data.gain3],
  ];

  return (
    <div className="node">
      <div className="node__header">Mixer</div>
      <div className="node__body">
        <div className="node__info">{data.id}</div>
        {channelGains.map(([channel, gain]) => (
          <div key={channel} className="node__info">Ch {channel}: {gain}</div>
        ))}
      </div>
      <Handle type="target" id="MixerInput_0" position={Position.Left} style={{ top: '20%' }}
        isValidConnection={(c) => c.sourceHandle !== 'PotiConnector'} />
      <Handle type="target" id="MixerInput_1" position={Position.Left} style={{ top: '40%' }}
        isValidConnection={(c) => c.sourceHandle !== 'PotiConnector'} />
      <Handle type="target" id="MixerInput_2" position={Position.Left} style={{ top: '60%' }}
        isValidConnection={(c) => c.sourceHandle !== 'PotiConnector'} />
      <Handle type="target" id="MixerInput_3" position={Position.Left} style={{ top: '80%' }}
        isValidConnection={(c) => c.sourceHandle !== 'PotiConnector'} />
      <Handle type="source" position={Position.Right} />
    </div>
  );
}
