from Core.Mapper.NodeMapper import NodeMapper
from Models.NodeModel import NodeModel
from Core.Node.Nodes import Compressor

@NodeMapper.registerNode("Compressor")
def create_compressor_node(nodeModel: NodeModel) -> Compressor:
    return Compressor(nodeModel.id, nodeModel.parameter, NodeMapper.mapPotis(nodeModel.Potis))