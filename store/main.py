from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from typing import Dict, Any
import uuid

app = FastAPI()

submissions = {}
reports = {}


@app.post("/submissions")
async def create_submission(student: str = Form(...), assignment: str = Form(...), file: UploadFile = File(...)):
    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="File is empty")

    sub_id = str(uuid.uuid4())
    submissions[sub_id] = {
        "id": sub_id,
        "student": student,
        "assignment": assignment,
        "filename": file.filename,
        "content": content,
        "report": None
    }
    return submissions[sub_id]


@app.get("/submissions/{sub_id}")
def get_submission(sub_id: str):
    if sub_id not in submissions:
        raise HTTPException(status_code=404, detail="Not found")
    sub = submissions[sub_id].copy()
    sub.pop("content", None)
    return sub


@app.post("/reports")
def save_report(sub_id: str, status: str, details: str):
    if sub_id not in submissions:
        raise HTTPException(status_code=404, detail="Submission not found")
    reports[sub_id] = {"status": status, "details": details}
    submissions[sub_id]["report"] = reports[sub_id]
    return reports[sub_id]


@app.get("/assignments/{assignment_id}/reports")
def get_assignment_reports(assignment_id: str):
    result = []
    for sub in submissions.values():
        if sub["assignment"] == assignment_id and sub["report"]:
            result.append({
                "student": sub["student"],
                "status": sub["report"]["status"],
                "details": sub["report"]["details"]
            })
    return result