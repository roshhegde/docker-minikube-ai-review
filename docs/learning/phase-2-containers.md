# Phase 2: containerize the FastAPI app

## What we built
A FastAPI service with three endpoints (`/healthz`, `/version`, `/echo`), tests, and a multi-stage Dockerfile that runs as a non-root user.

## The concept in plain words
- **Image:** a packaged, read-only snapshot of an app and everything it needs. Built once from a Dockerfile.
- **Container:** a running copy of an image. Many containers can come from one image.
- **Layer:** each Dockerfile instruction adds a layer. Docker caches layers, so copying `requirements.txt` before the code means dependencies aren't reinstalled on every code change.
- **Multi-stage build:** one stage installs dependencies with build tools, and a second, clean stage copies only the results. The final image is smaller and has fewer things an attacker can use.
- **Non-root user:** the process runs as an unprivileged user, so a bug in the app can do less damage.
- **Health check:** a request to `/healthz` that tells the platform whether the app is alive. Kubernetes uses the same idea for its probes in phase 3.

## Why these choices
- `python:3.12-slim` is small and maintained, which keeps the image and its vulnerability surface small.
- Pinned versions (`fastapi==0.115.6`) make builds repeatable. The same code builds to the same result next week.
- Uvicorn listens on `0.0.0.0` inside the container, so traffic from outside the container can reach it. Port 8080 avoids needing root for port 80.

## Trade-off
Pinning versions means we must update them ourselves. Dependabot (set up later) will open update PRs, so pinning doesn't leave us stuck on old versions.

## Talking points for a recruiter (60 seconds)
"I containerized a FastAPI service with a multi-stage Dockerfile. The final image is slim, runs as a non-root user, and has a health check. Pinned dependencies make the build reproducible, and tests run before anything is built."

## Likely interview questions
1. **What's the difference between an image and a container?** An image is the packaged template, and a container is a running instance of it.
2. **Why copy `requirements.txt` before the rest of the code?** Docker caches each layer. If only code changes, the slow dependency install is reused from cache.
3. **Why run as a non-root user?** If the app is compromised, the attacker only has that user's limited permissions, not root inside the container.
