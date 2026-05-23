from Core.Mapper.NodeMapper import NodeMapper
from Models.NodeModel import NodeModel
from Core.Node.Nodes import Mixer

@NodeMapper.registerNode("Mixer")
def create_mixer_node(nodeModel: NodeModel) -> Mixer:
    return Mixer(nodeModel.id, nodeModel.parameter)
