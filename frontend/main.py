import os
import requests
from fastapi import FastAPI

app = FastAPI()
PROCESSOR_URL = os.getenv("PROCESSOR_URL", "http://processor-service:8000")

@app.get("/")
def read_root():
    return {"status": "Frontend API operational", "endpoint": "POST /submit?text=value"}

@app.post("/submit")
def submit_data(text: str):
    # Pod-to-pod communication
    try:
        response = requests.post(f"{PROCESSOR_URL}/process", json={"text": text})
        return response.json()
    except Exception as e:
        return {"status": "error", "message": f"Processor connection failed: {str(e)}"}