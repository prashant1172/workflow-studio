from pydantic import BaseModel
from typing import List, Dict, Any

class WorkflowCreate(BaseModel):
    name: str
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]

class WorkflowResponse(BaseModel):
    id: int
    name: str
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]

    class Config:
        from_attributes = True   # ✅ replaces orm_mode

class ChatRequest(BaseModel):
    query: str

class ChatResponse(BaseModel):
    response: str

