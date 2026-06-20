import os
import requests
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()
STORAGE_URL = os.getenv("STORAGE_URL", "http://storage-service:8000")
POD_NAME = os.getenv("POD_NAME", "unknown-processor-pod")


class DataItem(BaseModel):
    text: str


@app.post("/process")
def process_data(item: DataItem):
    # Transformation: uppercase the text
    processed_text = item.text.upper()
    print(f"[{POD_NAME}] Processing: {item.text} -> {processed_text}")

    payload = {"processed_text": processed_text, "processed_by": POD_NAME}

    # Forward data to storage service
    try:
        response = requests.post(f"{STORAGE_URL}/save", json=payload)
        return {
            "status": "Processed",
            "processor_pod": POD_NAME,
            "storage_response": response.json()
        }
    except Exception as e:
        return {"status": "error", "message": f"Storage connection failed: {str(e)}"}