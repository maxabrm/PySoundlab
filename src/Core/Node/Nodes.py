import Core.Node.Node as node
from typing import Optional

#ToDo Nodes ausarbeiten

class AudioInput(node.Node):
    def __init__(self, id: str) -> None:
        super().__init__(id, "AudioInputI2S", None, None, None)

class AudioOutput(node.Node):
    def __init__(self, id: str) -> None:
        super().__init__(id, "AudioOutputI2S", None, None, None)

class Gain(node.Node):

    def __init__(self, id: str, parameter: Optional[dict], Poti: Optional[dict]) -> None:
        super().__init__(id, "AudioEffectWaveshaper", parameter, "Drive", Poti)

    def getNodeInitCode(self):
        return f"{self.teensyAudioClass} {self.id};\nfloat {self.id}_shape[9];\n"

    def getNodeSetupCode(self):
        drive = self.parameter.get('Gain', 1.0)
        code = f"for (int i = 0; i < 9; i++) {{\n"
        code += f"  float x = (i / 8.0) * 2.0 - 1.0;\n"
        code += f"  {self.id}_shape[i] = (2.0 / M_PI) * atan({drive} * x);\n"
        code += f"}}\n"
        code += f"{self.id}.shape({self.id}_shape, 9);\n"
        return code

    def getNodeLoopCode(self):
        drive = self.parameter.get('Gain', 1.0)
        code = ""
        if self.hasPoti() and self.Potis.get('Gain'):
            poti = self.Potis.get('Gain')
            code += f"float {self.id}_drive = 1.0 + ({poti.id}.getValue() * {poti.id}_divider) * 9.0;\n"
            code += f"for (int i = 0; i < 9; i++) {{\n"
            code += f"  float x = (i / 8.0) * 2.0 - 1.0;\n"
            code += f"  {self.id}_shape[i] = (2.0 / M_PI) * atan({self.id}_drive * x);\n"
            code += f"}}\n"
            code += f"{self.id}.shape({self.id}_shape, 9);\n"
        else:
            code += f"for (int i = 0; i < 9; i++) {{\n"
            code += f"  float x = (i / 8.0) * 2.0 - 1.0;\n"
            code += f"  {self.id}_shape[i] = (2.0 / M_PI) * atan({drive} * x);\n"
            code += f"}}\n"
            code += f"{self.id}.shape({self.id}_shape, 9);\n"
        return code


class Filter(node.Node):

    def __init__(self, id: str, parameter: Optional[dict], Poti: Optional[dict]) -> None:
        super().__init__(id, "AudioFilterStateVariable", parameter, "Frequency", Poti)

    def getNodeInitCode(self):
        return f"{self.teensyAudioClass} {self.id};\n"
    # toDo: Filter für Multiple parameter anpassen
    def getNodeSetupCode(self):
        code = f"{self.id}.frequency(0);\n"
        code += f"{self.id}.resonance(0);\n"
        return code
    # toDo: Filter für Multiple parameter anpassen
    def getNodeLoopCode(self):
        code = ""
        freq = freq = self.parameter.get('Frequency', 0)
        res  = res  = self.parameter.get('Resonance', 0)

        if self.hasPoti() and self.Potis.get('Frequency'):
            poit = self.Potis.get('Frequency')
            code += f"{self.id}.frequency({freq}*({poit.id}.getValue()*{poit.id}_divider));\n"
        else:
            code += f"{self.id}.frequency({freq});\n"

        if self.hasPoti() and self.Potis.get('Resonance'):
            poit = self.Potis.get('Resonance')
            code += f"{self.id}.resonance({res}*({poit.id}.getValue()*{poit.id}_divider));\n"
        else:
            code += f"{self.id}.resonance({res});\n"

        return code

#Implementieren benötigt multiple Connectors -> Graph Sort anpassen
class Delay(node.Node):

    def __init__(self, id: str, parameter: Optional[dict], Poti: Optional[dict]) -> None:
        super().__init__(id, "AudioDelay", parameter, "Delay Time", Poti)

    def getNodeInitCode(self):
        return super().getNodeInitCode()

    def getNodeSetupCode(self):
        return super().getNodeSetupCode()

    def getNodeLoopCode(self):
        return super().getNodeLoopCode()


class Reverb(node.Node):

    def __init__(self, id: str, parameter: Optional[dict], Poti: Optional[dict]) -> None:
        super().__init__(id, "AudioEffectFreeverb", parameter, "Reverb Time", Poti)

    def getNodeInitCode(self):
        return f"{self.teensyAudioClass} {self.id};\n"

    # toDo: Reverb für Multiple parameter anpassen
    def getNodeSetupCode(self):
       #Roomsize 0-1.0
        code = f"{self.id}.roomsize(0);\n"
        code += f"{self.id}.damping(0);\n"
        return code
    # toDo: Reverb Loop Code für Multiple parameter anpassen
    def getNodeLoopCode(self):
        code = ''
        damp = self.parameter.get('Damping', 0)
        room = self.parameter.get('Roomsize', 0) 

        if self.hasPoti() and self.Potis.get('Roomsize'):
            poit = self.Potis.get('Roomsize')
            code += f"{self.id}.roomsize({poit.id}.getValue()*{poit.id}_divider));\n"
        else:
            code += f"{self.id}.roomsize({room});\n"
        
        if self.hasPoti() and self.Potis.get('Damping'):
            poit = self.Potis.get('Damping')
            code += f"{self.id}.damping({poit.id}.getValue()*{poit.id}_divider));\n"
        else:
            code += f"{self.id}.damping({damp});\n"
        return code
    




