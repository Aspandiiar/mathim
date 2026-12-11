from collections import deque
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.routes import auth, jobs

app = FastAPI(
    title="Mathim API",
    description="Mathematics learning platform",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

auth_attempts: deque[float] = deque()


@app.middleware("http")
async def protect_browser_writes(request: Request, call_next):
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        origin = request.headers.get("origin")
        if (origin and origin != settings.frontend_origin) or request.headers.get("sec-fetch-site") == "cross-site":
            return JSONResponse({"detail": "Untrusted request origin"}, status_code=403)
        # A JSON-only write requires a CORS preflight for cross-origin browsers.
        if request.headers.get("content-type", "").split(";")[0].strip() != "application/json":
            return JSONResponse({"detail": "Expected application/json"}, status_code=415)
        if request.url.path in {"/auth/login", "/auth/register"}:
            now = time.monotonic()
            while auth_attempts and auth_attempts[0] <= now - 60:
                auth_attempts.popleft()
            if len(auth_attempts) >= 30:
                return JSONResponse({"detail": "Too many sign-in requests"}, status_code=429,
                                    headers={"Retry-After": "60"})
            auth_attempts.append(now)
    return await call_next(request)


app.include_router(auth.router)
app.include_router(jobs.router)


@app.get("/")
async def root():
    return {"message": "Welcome to Mathim API"}