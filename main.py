
from fastapi import FastAPI

app = FastAPI(
    title="KISAN AI",
    description="AI for Climate-Smart Agriculture",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "project": "KISAN AI",
        "message": "Welcome to KISAN AI!",
        "status": "Backend is working"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}

