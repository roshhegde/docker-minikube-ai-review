# Phase 3: Kubernetes on Minikube

## The concept in plain words

A container runs one process. Kubernetes runs many containers across machines, restarts them when they crash, and routes traffic to healthy copies. Minikube runs a small single-node Kubernetes cluster on your laptop, inside a Docker container, so you can learn the same tools used in production.

The objects in this phase:

- **Namespace**: a folder inside the cluster. We use `dev` and `prod` so the two environments don't share names or resources.
- **Deployment**: says "keep 1 (or 2) copies of this image running". It replaces crashed or outdated pods.
- **Pod**: one or more containers scheduled together. You rarely create pods directly.
- **Service**: a stable internal address (`ai-review-app`) that load-balances across the pods, even as pods are replaced.
- **ConfigMap**: settings kept outside the image. Here it holds `APP_ENV`.
- **Probes**: `readinessProbe` removes a pod from the Service until `/healthz` answers; `livenessProbe` restarts a pod that stops answering.
- **Kustomize overlays**: `k8s/base` holds the shared manifests. `overlays/dev` and `overlays/prod` change only what differs (namespace, replicas, `APP_ENV`). This avoids copy-pasting two near-identical sets of YAML.

## Why it's built this way

- Resource requests and limits keep one app from starving the node.
- `runAsNonRoot`, `readOnlyRootFilesystem` and dropped capabilities reduce what an attacker can do if the app is compromised.
- Separate namespaces give a clean place to apply different quotas or access rules later.

## Trade-offs

- A single-node Minikube cluster cannot show real node failure or zone spread. We simulate with replicas and probes only.
- A local image loaded with `minikube image load` skips the registry. It is fast, but it hides image-publishing problems until phase 5.
- Kustomize is simpler than Helm for two environments. Helm becomes worth it when there are many charts or values to template (optional phase 8).

## 60-second recruiter talking point

"I run the same FastAPI service in two Kubernetes namespaces on Minikube. One shared base defines the Deployment, Service, ConfigMap and health probes. Dev and prod are Kustomize overlays that change only the namespace, replica count and environment setting. Health probes keep traffic away from pods that aren't ready, and the containers run as non-root with a read-only filesystem."

## Likely interview questions

1. What's the difference between a Deployment and a Pod? (A Deployment manages a set of identical pods and rolls out changes.)
2. Readiness vs liveness probe: what happens when each fails? (Readiness removes the pod from the Service. Liveness restarts it.)
3. Why use Kustomize overlays instead of copying YAML? (One source of truth, and environments differ only where intended.)
4. Why set resource limits? (Stops one pod from using all node memory or CPU.)
