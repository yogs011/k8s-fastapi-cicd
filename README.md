# transcript-search

Lightweight FastAPI service for storing and searching video transcripts, packaged with Docker, Helm, and a GitHub Actions CI/CD pipeline.

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/health` | Health check for liveness/readiness probes |
| `GET` | `/version` | Returns `APP_VERSION` and stored transcript count |
| `POST` | `/transcripts` | Store a transcript (`{"video_id": "...", "text": "..."}`) |
| `GET` | `/transcripts/{id}` | Fetch a transcript by `video_id` |
| `GET` | `/search?q=...` | Keyword search ranked by term frequency |

## Local Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -v
uvicorn app.main:app --reload
```

Swagger UI is available at `http://localhost:8000/docs`.

## Docker

```bash
docker build -t transcript-search:local .
docker run --rm -p 8000:8000 transcript-search:local
```

## Kubernetes

Using plain manifests (e.g. with minikube):

```bash
minikube start
eval "$(minikube docker-env)"
docker build -t transcript-search:local .
kubectl apply -f k8s/
kubectl port-forward svc/transcript-search 8080:80
```

Using Helm:

```bash
./scripts/deploy_local.sh
```

To test a rolling update with Helm, update `replicaCount` or `appVersion` in `helm/transcript-search/values.yaml` and run `helm upgrade ts ./helm/transcript-search`.

## CI/CD

Defined in `.github/workflows/ci-cd.yml`:

- **test**: runs `pytest` on push and pull requests to `main`.
- **k8s-smoke-test**: builds the Docker image, loads it into a temporary `kind` cluster, installs the Helm chart, waits for rollout, and verifies `/health` and `/version`.
- **publish-image**: pushes the container image to `ghcr.io` on `main` tagged with the commit SHA and `latest`.

## Structure

```text
app/        FastAPI app and in-memory store
tests/      API tests
k8s/        Kubernetes Deployment and Service manifests
helm/       Helm chart for transcript-search
scripts/    Local minikube deployment script
.github/    GitHub Actions workflow
```
