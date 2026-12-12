# docker-minikube-ai-review

A learning project: one FastAPI service, packaged as a Docker image, run on Minikube, built and shipped with GitHub Actions, with an AI reviewer on every pull request.

See the plan: https://claude.ai/artifact/VTbpybHQ8N1UcdvDFbL8hJ

## Branches

| Branch | Purpose | Runs in |
|---|---|---|
| `feature/<name>` | One change | CI only |
| `develop` (default) | Non-production | Minikube namespace `dev` |
| `master` | Production | Minikube namespace `prod` |

Rules:
- Every change starts on a `feature/*` branch and goes in through a pull request into `develop`.
- `develop` reaches `master` only through a pull request, with one approval.
- No direct pushes or force pushes to `develop` or `master`.

## Status

- Phase 1: repository, branches and rules (this commit).
- Next: containerize the FastAPI app.

## Learning notes

One file per phase in [`docs/learning/`](docs/learning/).
