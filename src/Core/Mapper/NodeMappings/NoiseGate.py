from Core.Mapper.NodeMapper import NodeMapper
from Models.NodeModel import NodeModel
from Core.Node.Nodes import NoiseGate

@NodeMapper.registerNode("NoiseGate")
def create_noise_gate_node(nodeModel: NodeModel) -> NoiseGate:
    return NoiseGate(nodeModel.id, nodeModel.parameter, NodeMapper.mapPotis(nodeModel.Potis))
