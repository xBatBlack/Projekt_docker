from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class Task(BaseModel):
    title: str

@app.get("/health")
def health():
    return {"status": "ok"}
