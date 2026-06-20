import os
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()
DATA_DIR = "/app/data"
FILE_PATH = os.path.join(DATA_DIR, "results.txt")

# Create data directory on the mounted Volume if it does not exist
os.makedirs(DATA_DIR, exist_ok=True)


class SaveItem(BaseModel):
    processed_text: str
    processed_by: str


@app.post("/save")
def save_data(item: SaveItem):
    entry = f"Processor: {item.processed_by} | Data: {item.processed_text}\n"

    # Append to file on the mounted Volume
    with open(FILE_PATH, "a", encoding="utf-8") as f:
        f.write(entry)

    print(f"Saved to file: {entry.strip()}")
    return {"status": "Success", "entry": entry.strip()}