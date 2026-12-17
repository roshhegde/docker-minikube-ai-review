# Run on Minikube (phase 3)

The app runs in two namespaces, `dev` and `prod`, built from the same base in `k8s/base/`. Only the overlays differ.

## One-time setup

```bash
minikube start --driver=docker
kubectl version --client
```

## Build the image and load it into Minikube

Phase 3 uses a local image. Phase 5 replaces this with an image from GHCR.

```bash
docker build -t docker-minikube-ai-review:dev .
minikube image load docker-minikube-ai-review:dev
```

## Deploy

```bash
kubectl apply -f k8s/namespaces.yaml
kubectl apply -k k8s/overlays/dev
kubectl apply -k k8s/overlays/prod
kubectl -n dev rollout status deploy/ai-review-app
kubectl -n prod rollout status deploy/ai-review-app
```

## Check it works

```bash
kubectl -n dev port-forward svc/ai-review-app 8080:80
curl -s localhost:8080/healthz    # {"status":"ok"}
curl -s localhost:8080/version    # {"version":"0.1.0","environment":"dev"}
```

Use `prod` in place of `dev` to check the prod copy. Stop the port-forward with Ctrl+C.

## Watch it in the dashboard

```bash
minikube dashboard
```

Pick a namespace from the list at the top to see its Deployment, Pods and Service.

## Clean up

```bash
kubectl delete namespace dev prod
```
