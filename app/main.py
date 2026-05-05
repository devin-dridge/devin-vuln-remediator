import requests as http_requests
from fastapi import FastAPI, Request, HTTPException
from app.orchestrator import handle_github_issue_event
from app.metrics import init_db, get_summary, list_tasks

app = FastAPI(title="Devin Vulnerability Remediator")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/metrics")
def metrics():
    return get_summary()


@app.get("/tasks")
def tasks():
    return list_tasks()


@app.post("/webhook/github")
async def github_webhook(request: Request):
    payload = await request.json()

    try:
        result = handle_github_issue_event(payload)
        return {"status": "ok", "result": result}
    except KeyError as exc:
        raise HTTPException(status_code=400, detail=f"Missing expected field: {exc}") from exc
    except http_requests.HTTPError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
