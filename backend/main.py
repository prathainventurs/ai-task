import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from backend.api.calendly import router as calendly_router
load_dotenv()

app = FastAPI(
    title="Calendly Mock API",
    version="1.0.0",
    description="Mock endpoints for availability & booking (clinic scheduling)."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(calendly_router, prefix="/api")

@app.get("/", tags=["Health"])
def health():
    return {"status": "ok"}
