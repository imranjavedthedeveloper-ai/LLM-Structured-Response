from pydantic import BaseModel
from typing import Literal,Optional,List


class Query(BaseModel):
    question:str


ModalityType=Literal["voice_only","visual_only","voice_and_visual"]

class LLMStructuredResponse(BaseModel):
    modality: ModalityType
    short_answer: str
    detailed_answer: Optional[str] = None
    items: Optional[List[str]] = None
