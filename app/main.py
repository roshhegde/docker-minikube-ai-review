"""A small FastAPI service used to learn Docker, Kubernetes and CI/CD."""

import os

from fastapi import FastAPI

APP_VERSION = os.getenv("APP_VERSION", "0.1.0")
APP_ENV = os.getenv("APP_ENV", "local")

app = FastAPI(title="docker-minikube-ai-review", version=APP_VERSION)


@app.get("/healthz")
def healthz() -> dict:
    """Liveness and readiness target. Returns 200 while the process can serve."""
    return {"status": "ok"}


@app.get("/version")
def version() -> dict:
    """Which build is running, and in which environment."""
    return {"version": APP_VERSION, "environment": APP_ENV}


@app.post("/echo")
def echo(payload: dict) -> dict:
    """Return whatever JSON was sent. Handy for testing requests end to end."""
    return {"received": payload}
