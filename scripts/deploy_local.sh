#!/usr/bin/env bash
# Build the image and deploy it to a local minikube cluster with Helm.
set -euo pipefail

IMAGE=transcript-search:local

minikube status >/dev/null 2>&1 || minikube start
eval "$(minikube docker-env)"          # build inside minikube's Docker daemon
docker build -t "$IMAGE" .

helm upgrade --install ts ./helm/transcript-search \
  --set image.repository=transcript-search --set image.tag=local
kubectl rollout status deployment/ts --timeout=120s
kubectl get pods,svc

echo
echo "Test it:  kubectl port-forward svc/ts 8080:80   then   curl localhost:8080/health"
