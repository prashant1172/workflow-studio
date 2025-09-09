from fastapi import FastAPI
from app.routers import chat, documents, workflows

app = FastAPI(title="Workflow Studio Backend 🚀")

# include routers
app.include_router(chat.router, prefix="/chat", tags=["Chat"])
app.include_router(documents.router, prefix="/documents", tags=["Documents"])
app.include_router(workflows.router, prefix="/workflows", tags=["Workflows"])

@app.get("/")
def root():
    return {"message": "Backend running successfully!"}

