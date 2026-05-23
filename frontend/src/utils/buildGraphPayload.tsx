import type { Node, Edge } from '@xyflow/react';

export function buildGraphPayload(nodes: Node[], edges: Edge[]) {
  type NodeData = Record<string, unknown>;
  type PotiEntry = { id: string; inputPin: unknown; resistance: number; maxValue: number };

  const potiNodes = new Set(nodes.filter((n) => n.type === 'Poti').map((n) => n.id));

  // potisByTarget[targetNodeId][paramKey] = potiNode
  const potisByTarget: Record<string, Record<string, Node>> = {};
  const potiEdgeIds = new Set<string>();

  for (const edge of edges) {
    if (potiNodes.has(edge.source)) {
      const potiNode = nodes.find((n) => n.id === edge.source)!;
      const paramKey = edge.targetHandle?.replace('PotiAdapter_', '') ?? '';
      if (!potisByTarget[edge.target]) potisByTarget[edge.target] = {};
      potisByTarget[edge.target][paramKey] = potiNode;
      potiEdgeIds.add(edge.id);
    }
  }

  function buildPotisField(nodeId: string): Record<string, PotiEntry> | undefined {
    const potisForNode = potisByTarget[nodeId];
    if (!potisForNode) return undefined;
    return Object.fromEntries(
      Object.entries(potisForNode).map(([key, potiNode]) => {
        const pd = potiNode.data as NodeData;
        return [key, { id: potiNode.id, inputPin: pd.inputPin, resistance: Number(pd.resistance), maxValue: Number(pd.maxValue) }];
      })
    );
  }

  const mappedNodes = nodes
    .filter((n) => n.type !== 'Poti')
    .map((n) => {
      const d = n.data as NodeData;
      const base = { id: n.id };
      const Potis = buildPotisField(n.id);

      if (n.type === 'AudioInput')  return { ...base, type: 'AudioInput', inputPin: d.inputPin, parameter: { LineInLevel: Number(d.lineInLevel), InputSelect: String(d.inputSelect) } };
      if (n.type === 'AudioOutput') return { ...base, type: 'AudioOutput', inputPin: d.outputPin, parameter: { Volume: Number(d.volume) } };
      if (n.type === 'Gain')   return { ...base, type: 'Gain',   parameter: { Gain: Number(d.gain) }, Potis };
      if (n.type === 'Filter') return { ...base, type: 'Filter', parameter: { Frequency: Number(d.frequency), Resonance: Number(d.resonance) }, Potis };
      if (n.type === 'Delay')  return { ...base, type: 'Delay',  parameter: { DelayTime: Number(d.delayTime), MaxDelayTime: Number(d.maxDelayTime) }, Potis };
      if (n.type === 'Reverb') return { ...base, type: 'Reverb', parameter: { RoomSize: Number(d.roomSize), Damping: Number(d.damping) }, Potis };
      if (n.type === 'NoiseGate') return { ...base, type: 'NoiseGate', parameter: { Threshold: Number(d.threshold), Attack: Number(d.attack), Release: Number(d.release), Hysteresis: Number(d.hysteresis) }, Potis };
      if (n.type === 'Compressor') return { ...base, type: 'Compressor', parameter: { Threshold: Number(d.threshold), Ratio: Number(d.ratio), Attack: Number(d.attack), Release: Number(d.release), Gain: Number(d.gain) }, Potis };
      if (n.type === 'Mixer') return { ...base, type: 'Mixer', parameter: { Gain0: Number(d.gain0), Gain1: Number(d.gain1), Gain2: Number(d.gain2), Gain3: Number(d.gain3) } };
    }).filter(Boolean);

  const connections = edges
    .filter((e) => !potiEdgeIds.has(e.id))
    .map((e, i) => {
      const node2_channel = e.targetHandle?.startsWith('MixerInput_')
        ? parseInt(e.targetHandle.replace('MixerInput_', ''))
        : 0;
      return { id: i, node1_id: e.source, node1_channel: 0, node2_id: e.target, node2_channel };
    });

  return { nodes: mappedNodes, connections };
}
