import sqlite3
from uuid import uuid4
from fastapi import Depends, FastAPI, HTTPException
from database import get_db_conn, insert_job, get_job, init_db
from models import Input_File, File
from contextlib import asynccontextmanager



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

