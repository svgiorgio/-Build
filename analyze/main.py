from fastapi import FastAPI
from pydantic import BaseModel
import requests
import os

app = FastAPI()
STORE_URL = os.getenv("STORE_URL", "http://store:8000")


class AnalyzeRequest(BaseModel):
    submission_id: str


@app.post("/analyze")
def analyze(data: AnalyzeRequest):
    resp = requests.get(f"{STORE_URL}/submissions/{data.submission_id}")
    if resp.status_code != 200:
        return {"status": "error", "details": "Submission not found"}

    sub = resp.json()

    if sub["filename"].endswith(".py"):
        status = "success"
        details = "Python file detected. Basic check passed."
    elif sub["filename"].endswith(".c") or sub["filename"].endswith(".cpp"):
        status = "success"
        details = "C/C++ file detected. Basic check passed."
    elif sub["filename"].endswith(".zip"):
        status = "success"
        details = "Archive detected."
    else:
        status = "failed"
        details = "Unknown file extension. Cannot analyze."

    requests.post(f"{STORE_URL}/reports?sub_id={data.submission_id}&status={status}&details={details}")

    return {"status": status, "details": details}