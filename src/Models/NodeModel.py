from pydantic import BaseModel
from typing import Optional

class PotiModel(BaseModel):
    id: str
    inputPin: str
    resistance: float
    maxValue: float

class NodeModel(BaseModel):
    id: str
    type: str
    inputPin: Optional[str] = None
    Potis: Optional[dict[str, PotiModel]] = None
    parameter: Optional[dict[str, float]] = None