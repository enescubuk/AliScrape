import uuid
from typing import Literal

# In-memory job store: {job_id: job_dict}
_jobs: dict[str, dict] = {}


def create_job(products: list[dict]) -> str:
    job_id = str(uuid.uuid4())[:8]
    _jobs[job_id] = {
        "status": "running",  # running | done | error
        "total": len(products),
        "processed": 0,
        "results": [],
        "error": None,
    }
    return job_id


def get_job(job_id: str) -> dict | None:
    return _jobs.get(job_id)


def set_error(job_id: str, msg: str):
    if job_id in _jobs:
        _jobs[job_id]["status"] = "error"
        _jobs[job_id]["error"] = msg
