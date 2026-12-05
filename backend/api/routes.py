import time
import uuid

from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

import config
from workflow.graph import STAGES, graph

router = APIRouter()
JOBS: dict[str, dict] = {}  # in-memory job store; reports persist on disk


class ResearchRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=300, examples=["Impact of solid-state batteries on EVs"])


def _run(job_id: str, topic: str) -> None:
    job = JOBS[job_id]
    try:
        job["status"] = "running"
        for update in graph.stream({"job_id": job_id, "topic": topic}, stream_mode="updates"):
            for node, out in update.items():
                job["stage"] = node
                job["history"].append(node)
                if "sources" in out:
                    job["sources"] = len(out["sources"])
                if "revisions" in out:
                    job["revisions"] = out["revisions"]
                if out.get("review_warning"):
                    job.setdefault("warnings", []).append(out["review_warning"])
        job["status"] = "done"
    except Exception as exc:
        job["status"], job["error"] = "failed", str(exc)


@router.post("/research", status_code=202)
def start_research(req: ResearchRequest, background: BackgroundTasks):
    job_id = uuid.uuid4().hex[:12]
    JOBS[job_id] = {"job_id": job_id, "topic": req.topic, "status": "queued", "stage": None,
                    "history": [], "sources": 0, "revisions": 0, "error": None,
                    "warnings": [], "created": time.time()}
    background.add_task(_run, job_id, req.topic)
    return {"job_id": job_id}


@router.get("/research/{job_id}")
def get_status(job_id: str):
    if job_id not in JOBS:
        raise HTTPException(404, "Unknown job_id")
    return {**JOBS[job_id], "stages": STAGES}


@router.get("/reports/{job_id}")
def get_report(job_id: str, format: str = "md"):
    if format not in ("md", "pdf"):
        raise HTTPException(400, "format must be 'md' or 'pdf'")
    path = config.REPORTS_DIR / f"{job_id}.{format}"
    if not path.exists():
        raise HTTPException(404, "Report not ready")
    media = "application/pdf" if format == "pdf" else "text/markdown; charset=utf-8"
    return FileResponse(path, media_type=media, filename=f"report-{job_id}.{format}")
