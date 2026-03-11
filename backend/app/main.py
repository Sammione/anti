from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from .agents.engineer import app_graph
from .config import settings
import uuid
import os

app = FastAPI(title="Antigravity AI Dev Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TaskRequest(BaseModel):
    task: str
    github_repo: str

@app.post("/execute")
async def execute_task(request: TaskRequest):
    # Unique branch name for this task
    branch_name = f"ai-dev-{uuid.uuid4().hex[:8]}"
    repo_path = os.path.join(settings.WORKDIR, branch_name)
    
    initial_state = {
        "task": request.task,
        "plan": [],
        "current_step": 0,
        "code_changes": [],
        "errors": [],
        "iterations": 0,
        "branch_name": branch_name,
        "repo_path": repo_path,
        "codebase_context": "",
        "proposals": []
    }
    
    try:
        final_state = app_graph.invoke(initial_state)
        return {
            "status": "success",
            "pr_url": final_state.get("pr_url"),
            "plan": final_state.get("plan")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
