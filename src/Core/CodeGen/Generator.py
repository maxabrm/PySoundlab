import Core.Node.Nodes as nodes
import Core.Graph.Graph as graph

class CodeGenerator:


    code: str
    audioGraph: graph.Graph

    def __init__(self, audioGraph: graph.Graph) -> None:
        self.code = ""
        self.audioGraph = audioGraph

    def generate_code(self, audioGraph: graph.Graph):
        self.audioGraph = audioGraph
        self.code = ""

         #initialize libraries -> Bei zeiten mal an die Nodes anpassen, damit nur die benötigten Libraries inkludiert werden
        self.code += "//Generated Code\n\n"
        hasPoti = any(node.hasPoti() for node in self.audioGraph.nodes)
        if hasPoti:
            self.code += "#include <ResponsiveAnalogRead.h>\n"  # Poti Werte auslesen
        self.code += "#include <Audio.h>\n"
        self.code += "#include <Wire.h>\n"
        self.code += "#include <SPI.h>\n"
        self.code += "#include <SD.h>\n"
        self.code += "#include <SerialFlash.h>\n"
        if any(isinstance(node, (nodes.NoiseGate, nodes.Compressor)) for node in self.audioGraph.nodes):
            self.code += "#include <AudioEffectDynamics.h>\n"
        if any(isinstance(node, nodes.Gain) for node in self.audioGraph.nodes):
            self.code += "#include <math.h>\n"
        self.code += "\n"

        # self.code += "const float Divider = 1.0/1023.0;\n\n" #Konstante für die Umrechnung der Poti Werte wird nun pro Poti ermittelt 


        #initialize objects code
        for node in self.audioGraph.nodes:
            self.code+=f"// Setup {node.getID()}\n"
            if node.hasPoti():
                for poti in node.getPoti().values():    
                    self.code+=poti.getPotiInitCode()
            self.code+=node.getNodeInitCode()
        
        self.code += "/// Initialize Connections\n\n"
        for connection in self.audioGraph.connections:
            self.code += connection.getConnectionCode()
        self.code += "\n"

        #setup
        self.code += "void setup() {\n"
        self.code += f"  AudioMemory({self.audioGraph.getTotalAudioMemory()});\n"
        for node in self.audioGraph.nodes:
            for line in node.getNodeSetupCode().splitlines(keepends=True):
                self.code += "  " + line
        self.code += "}\n\n"

        #main loop
        self.code += "void loop() {\n"
        for node in self.audioGraph.nodes:
            if node.hasPoti():
                for poti in node.getPoti().values():
                    self.code += "  " + poti.getPotiLoopCode()
            loopCode = node.getNodeLoopCode()
            for line in loopCode.splitlines(keepends=True):
                self.code += "  " + line
        self.code += "}\n"
        return self.code


       

   