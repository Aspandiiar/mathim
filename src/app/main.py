
from fastapi import FastAPI

from app.api.routes import courses


app = FastAPI(
    title="Mathim API",
    description="Mathematics learning platform",
    version="1.0.0",
)

app.include_router(courses.router)


@app.get("/")
async def root():
    return {
        "message": "Welcome to Mathim API"
    }
