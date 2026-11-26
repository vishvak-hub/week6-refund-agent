from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app import store, guards, ratelimit
from app.agent import run_agent, resume_run

app = FastAPI(title="Refund Agent")


class RunRequest(BaseModel):
    user_id: str
    message: str


@app.post("/runs")
async def create_run(req: RunRequest):
    ok, reason = guards.check_input(req.message)
    if not ok:
        raise HTTPException(status_code=400, detail=reason)
    if not ratelimit.allow(req.user_id):
        raise HTTPException(status_code=429, detail="rate limit: max 5 agent runs per user per hour")
    return await run_agent(req.message, user_id=req.user_id)


@app.get("/pending-actions")
def pending_actions():
    return store.list_pending()


async def _decide(pid: int, approved: bool):
    row = store.get_pending(pid)
    if row is None:
        raise HTTPException(status_code=404, detail="pending action not found")
    if row["status"] != "pending":
        raise HTTPException(status_code=409, detail="already " + row["status"])
    return await resume_run(pid, approved)


@app.post("/pending-actions/{pid}/approve")
async def approve(pid: int):
    return await _decide(pid, True)


@app.post("/pending-actions/{pid}/reject")
async def reject(pid: int):
    return await _decide(pid, False)
