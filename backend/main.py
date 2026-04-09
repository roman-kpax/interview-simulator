from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.routers import interview, audio

app = FastAPI(title="AI Interview Simulator")

# CORS — allow all origins for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(interview.router)
app.include_router(audio.router)

# Serve frontend as static files
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
