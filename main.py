from uuid import uuid4
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict


app = FastAPI()

class Input_File(BaseModel):
    model_config = ConfigDict(extra = 'forbid')
    filename: str

class File(Input_File):
    id: str
    status: str


jobs = {}

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/jobs", status_code=201)
async def submit_file(input_file: Input_File):
    file = File(**input_file.model_dump(),
                id = str(uuid4()),
                status = "pending")
    jobs[file.id] = file
    return file

@app.get("/jobs/{job_id}", status_code=200)
async def get_file(job_id: str):
    if job_id in jobs:
        return jobs[job_id]
    raise HTTPException(status_code=404, detail=f"Job: {job_id} not found")

