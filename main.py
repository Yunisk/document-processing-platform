import sqlite3
import logging
from uuid import uuid4
from fastapi import Depends, FastAPI, HTTPException
from database import get_db_conn, insert_job, get_job, init_db, save_summary
from models import Input_File, File
from contextlib import asynccontextmanager
from summarizer import SummaryError, summarize

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/jobs", status_code=201)
def submit_file(input_file: Input_File, conn: sqlite3.Connection = Depends(get_db_conn)):
    file = File(id = str(uuid4()),
                **input_file.model_dump(),
                status = "pending")
    insert_job(conn, file)
    return file

@app.get("/jobs/{job_id}", status_code=200)
def get_file(job_id: str, conn: sqlite3.Connection = Depends(get_db_conn)):
    file = get_job(conn, job_id)
    if file is not None:
        return file
    raise HTTPException(status_code=404, detail=f"Job: {job_id} not found")

@app.post("/jobs/{job_id}/summary", status_code=200)
def create_summary(job_id: str, conn: sqlite3.Connection = Depends(get_db_conn)):
    file = get_job(conn, job_id)

    if file is None:
        raise HTTPException(status_code=404, detail=f"Job: {job_id} not found")
    if not file["text"].strip():
        raise HTTPException(status_code=400, detail="This job has no text to summarize")

    try:
        summary = summarize(file["text"])
    except SummaryError as err:
        logger.error("Summary failed for job %s: %s", job_id, err)
        save_summary(conn, job_id, "failed")
        raise HTTPException(status_code=502, detail="The AI summary failed. Please try again.")

    save_summary(conn, job_id, "complete", summary)
    return get_job(conn, job_id)