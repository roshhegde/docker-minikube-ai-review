# docker-minikube-ai-review

A learning project: one FastAPI service, packaged as a Docker image, run on Minikube, built and shipped with GitHub Actions, with an AI reviewer on every pull request.

See the plan: https://claude.ai/artifact/VTbpybHQ8N1UcdvDFbL8hJ

## Run it

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
bash scripts/check.sh   # lint, format and tests: the same checks CI runs
uvicorn app.main:app --port 8080
```

With Docker:

```bash
docker build -t docker-minikube-ai-review:local .
docker run --rm -p 8080:8080 docker-minikube-ai-review:local
curl localhost:8080/healthz
```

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

- Phase 1: repository, branches and rules. Done.
- Phase 2: FastAPI app, tests and Dockerfile. Done.
- Phase 4: CI quality gates. Done.
- Phase 3: Kubernetes manifests (`k8s/`) for dev and prod on Minikube. This PR. Steps are in [`docs/minikube.md`](docs/minikube.md).
- Phase 6: AI PR reviewer with Ollama (merged).
- Claude Code guardrails: `CLAUDE.md`, `.claude/settings.json` (deny rules and a Stop hook) and `scripts/check.sh`, which CI runs too. See [`docs/learning/claude-code-guardrails.md`](docs/learning/claude-code-guardrails.md).
- Next: publish images to GHCR and deploy to dev on merge (phase 5).

## AI review

Every PR gets one advisory comment from a local model (Ollama). It never blocks or approves. See `scripts/ai_review.py` and `.github/workflows/ai-review.yml`.

## Learning notes

One file per phase in [`docs/learning/`](docs/learning/).
