import Core.Node.Node as node
from typing import Optional

#ToDo Nodes ausarbeiten

class AudioInput(node.Node):
    def __init__(self, id: str, parameter: Optional[dict] = None) -> None:
        super().__init__(id, "AudioInputI2S", parameter, None, None)

    def getAudioMemoryBlocks(self) -> int:
        return 2

    def getNodeInitCode(self):
        return f"AudioControlSGTL5000 sgtl5000;\n{self.teensyAudioClass} {self.id};\n"

    def getNodeSetupCode(self):
        level        = self.parameter.get('LineInLevel', 10)
        input_select = self.parameter.get('InputSelect', 'AUDIO_INPUT_LINEIN')
        code  = "sgtl5000.enable();\n"
        code += f"sgtl5000.inputSelect({input_select});\n"
        code += f"sgtl5000.lineInLevel({int(level)});\n"
        return code

    def getNodeLoopCode(self):
        return ""

class AudioOutput(node.Node):
    def __init__(self, id: str, parameter: Optional[dict] = None) -> None:
        super().__init__(id, "AudioOutputI2S", parameter, None, None)

    def getAudioMemoryBlocks(self) -> int:
        return 2

    def getNodeInitCode(self):
        return f"{self.teensyAudioClass} {self.id};\n"

    def getNodeSetupCode(self):
        volume = self.parameter.get('Volume', 0.8)
        return f"sgtl5000.volume({volume});\n"

    def getNodeLoopCode(self):
        return ""

class Gain(node.Node):

    def __init__(self, id: str, parameter: Optional[dict], Poti: Optional[dict]) -> None:
        super().__init__(id, "AudioEffectWaveshaper", parameter, "Drive", Poti)

    def getNodeInitCode(self):
        return f"{self.teensyAudioClass} {self.id};\nfloat {self.id}_shape[9];\n"

    def getNodeSetupCode(self):
        drive = self.parameter.get('Gain', 1.0)
        code = f"for (int i = 0; i < 9; i++) {{\n"
        code += f"  float x = (i / 8.0) * 2.0 - 1.0;\n"
        code += f"  {self.id}_shape[i] = (2.0 / M_PI) * atanf({drive} * x);\n"
        code += f"}}\n"
        code += f"{self.id}.shape({self.id}_shape, 9);\n"
        return code

    def getNodeLoopCode(self):
        code = ""
        if self.hasPoti() and self.Potis.get('Gain'):
            poti = self.Potis.get('Gain')
            code += f"float {self.id}_drive = 1.0 + ({poti.id}.getValue() * {poti.id}_divider) * 9.0;\n"
            code += f"for (int i = 0; i < 9; i++) {{\n"
            code += f"  float x = (i / 8.0) * 2.0 - 1.0;\n"
            code += f"  {self.id}_shape[i] = (2.0 / M_PI) * atanf({self.id}_drive * x);\n"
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
        freq = self.parameter.get('Frequency', 0)
        res  = self.parameter.get('Resonance', 0.7)
        code = f"{self.id}.frequency({freq});\n"
        code += f"{self.id}.resonance({res});\n"
        return code
    # toDo: Filter für Multiple parameter anpassen
    def getNodeLoopCode(self):
        code = ""
        if self.hasPoti() and self.Potis.get('Frequency'):
            poit = self.Potis.get('Frequency')
            code += f"{self.id}.frequency(({poit.id}.getValue()*{poit.id}_divider));\n"
        if self.hasPoti() and self.Potis.get('Resonance'):
            poit = self.Potis.get('Resonance')
            code += f"{self.id}.resonance(({poit.id}.getValue()*{poit.id}_divider));\n"
        return code

class Delay(node.Node):

    def __init__(self, id: str, parameter: Optional[dict], Poti: Optional[dict]) -> None:
        super().__init__(id, "AudioEffectDelay", parameter, "DelayTime", Poti)

    def getNodeInitCode(self):
        return f"{self.teensyAudioClass} {self.id};\n"

    def getNodeSetupCode(self):
        delay_time = self.parameter.get('DelayTime', 0)
        return f"{self.id}.delay(0, {delay_time});\n"

    def getAudioMemoryBlocks(self) -> int:
        max_delay = self.parameter.get('MaxDelayTime', self.parameter.get('DelayTime', 0))
        return max(int(max_delay / 2.9) + 10, 16)

    def getNodeLoopCode(self):
        if self.hasPoti() and self.Potis.get('DelayTime'):
            poti = self.Potis.get('DelayTime')
            max_delay = self.parameter.get('MaxDelayTime', self.parameter.get('DelayTime', 0))
            return f"{self.id}.delay(0, {poti.id}.getValue() * {poti.id}_divider * {max_delay});\n"
        return ""


class Reverb(node.Node):

    def __init__(self, id: str, parameter: Optional[dict], Poti: Optional[dict]) -> None:
        super().__init__(id, "AudioEffectFreeverb", parameter, "Reverb Time", Poti)

    def getNodeInitCode(self):
        return f"{self.teensyAudioClass} {self.id};\n"


    def getNodeSetupCode(self):
        room = self.parameter.get('RoomSize', 0)
        damp = self.parameter.get('Damping', 0)
        code = f"{self.id}.roomsize({room});\n"
        code += f"{self.id}.damping({damp});\n"
        return code

    def getNodeLoopCode(self):
        code = ''
        if self.hasPoti() and self.Potis.get('RoomSize'):
            poit = self.Potis.get('RoomSize')
            code += f"{self.id}.roomsize({poit.id}.getValue()*{poit.id}_divider);\n"
        if self.hasPoti() and self.Potis.get('Damping'):
            poit = self.Potis.get('Damping')
            code += f"{self.id}.damping({poit.id}.getValue()*{poit.id}_divider);\n"
        return code
    

class NoiseGate(node.Node):

    def __init__(self, id: str, parameter: Optional[dict], Poti: Optional[dict]) -> None:
        super().__init__(id, "AudioEffectDynamics", parameter, "NoiseGate", Poti)

    def getNodeInitCode(self):
        return f"AudioEffectDynamics {self.id};\n"

    def getNodeSetupCode(self):
        threshold  = self.parameter.get('Threshold', -50.0)
        attack     = self.parameter.get('Attack', 0.03)
        release    = self.parameter.get('Release', 0.3)
        hysteresis = self.parameter.get('Hysteresis', 6.0)
        return f"{self.id}.gate({threshold}, {attack}, {release}, {hysteresis});\n"

    def getNodeLoopCode(self):
        if self.hasPoti() and self.Potis.get('Threshold'):
            poti       = self.Potis.get('Threshold')
            attack     = self.parameter.get('Attack', 0.03)
            release    = self.parameter.get('Release', 0.3)
            hysteresis = self.parameter.get('Hysteresis', 6.0)
            return f"{self.id}.gate(({poti.id}.getValue() * {poti.id}_divider * 110.0) - 110.0, {attack}, {release}, {hysteresis});\n"
        return ""


# hier nochmal gucken welche Paramter per Poti steuerbar sein sollten 
class Compressor(node.Node):

    def __init__(self, id: str, parameter: Optional[dict], Poti: Optional[dict]) -> None:
        super().__init__(id, "AudioEffectDynamics", parameter, "Compressor", Poti)

    def getNodeInitCode(self):
        return f"AudioEffectDynamics {self.id};\n"

    def getNodeSetupCode(self):
        threshold  = self.parameter.get('Threshold', -20.0)
        attack     = self.parameter.get('Attack', 0.01)
        release    = self.parameter.get('Release', 0.1)
        ratio = self.parameter.get('Ratio', 4.0)
        gain = self.parameter.get('Gain', 6.0)
        return f"{self.id}.compress({threshold}, {ratio}, {attack}, {release}, {gain});\n"

    def getNodeLoopCode(self):
        if self.hasPoti() and self.Potis.get('Threshold'):
            poti    = self.Potis.get('Threshold')
            attack  = self.parameter.get('Attack', 0.01)
            release = self.parameter.get('Release', 0.1)
            ratio   = self.parameter.get('Ratio', 4.0)
            gain    = self.parameter.get('Gain', 6.0)
            return f"{self.id}.compress(({poti.id}.getValue() * {poti.id}_divider * 110.0) - 110.0, {ratio}, {attack}, {release}, {gain});\n"
        return ""

class Mixer(node.Node):

    def __init__(self, id: str, parameter: Optional[dict] = None) -> None:
        super().__init__(id, "AudioMixer4", parameter, "Mixer", None)

    def getNodeInitCode(self):
        return f"AudioMixer4 {self.id};\n"

    def getNodeSetupCode(self):
        code = ""
        for i in range(4):
            gain = self.parameter.get(f'Gain{i}', 1.0) if self.parameter else 1.0
            code += f"{self.id}.gain({i}, {gain});\n"
        return code

    def getNodeLoopCode(self):
        return ""

    def getAudioMemoryBlocks(self) -> int:
        return 4

# Next up: PitchShifter, Chorus, Flanger
