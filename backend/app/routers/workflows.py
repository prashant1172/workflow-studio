from fastapi import APIRouter
from app.schemas import WorkflowCreate
from typing import List

router = APIRouter()
workflows = []  # in-memory for now

@router.post("/")
def save_workflow(payload: WorkflowCreate):
    workflows.append(payload.dict())
    return {"message": "Workflow saved!", "workflows": workflows}

@router.get("/")
def get_workflows():
    return workflows
