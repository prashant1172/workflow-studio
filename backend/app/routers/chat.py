# backend/app/routers/chat.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas import ChatRequest, ChatResponse
from app.models import Workflow, ChatLog
from app.deps import get_db
from app.services.orchestrator import execute_workflow

router = APIRouter()

@router.post("/", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    wf = db.query(Workflow).filter(Workflow.id == payload.workflow_id).first()
    if not wf:
        raise HTTPException(404, "Workflow not found")
    nodes = wf.nodes
    edges = wf.edges
    response_text = execute_workflow(nodes, edges, payload.query, payload.override_prompt)
    log = ChatLog(workflow_id=wf.id, query=payload.query, response=response_text)
    db.add(log); db.commit()
    return {"response": response_text}
