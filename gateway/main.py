from fastapi import FastAPI, UploadFile, File, Form, HTTPException
import requests
import os

app = FastAPI()
STORE_URL = os.getenv("STORE_URL", "http://store:8000")
ANALYZE_URL = os.getenv("ANALYZE_URL", "http://analyze:8000")


@app.post("/api/submit")
async def submit_work(student: str = Form(...), assignment: str = Form(...), file: UploadFile = File(...)):
    try:
        content = await file.read()
        files = {'file': (file.filename, content, file.content_type)}
        data = {'student': student, 'assignment': assignment}

        store_resp = requests.post(f"{STORE_URL}/submissions", data=data, files=files)
        if store_resp.status_code != 200:
            raise HTTPException(status_code=500, detail="Store Service Error")

        sub_data = store_resp.json()
        sub_id = sub_data["id"]

        analyze_resp = requests.post(f"{ANALYZE_URL}/analyze", json={"submission_id": sub_id})
        if analyze_resp.status_code != 200:
            raise HTTPException(status_code=500, detail="Analyze Service Error")

        return {"submission": sub_data, "report": analyze_resp.json()}
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail="Сервис временно недоступен")


@app.get("/api/assignments/{assignment_id}/reports")
def get_reports(assignment_id: str):
    try:
        resp = requests.get(f"{STORE_URL}/assignments/{assignment_id}/reports")
        return resp.json()
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail="Сервис временно недоступен")