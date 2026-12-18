# Phases 3 and 5: what broke and why

Real problems we hit while moving the app to Minikube and GHCR. Each one teaches a habit for production.

## 1. The image was built on the laptop

**What happened:** the first Minikube deploy used `docker build` on the Mac and `minikube image load`.

**Why it's wrong in production:** nobody can reproduce a laptop build, and it skips every CI check.

**Fix:** CI builds the image and pushes it to GHCR. Minikube only pulls it. This is phase 5.

## 2. The image was amd64 only

**What happened:** pods showed `no matching manifest for linux/arm64/v8`. The CI runner is amd64, and the Mac is Apple Silicon (arm64).

**Why:** an image is built for one CPU architecture unless you ask for more.

**Fix:** `docker/build-push-action` with `platforms: linux/amd64,linux/arm64`, plus QEMU and Buildx.

**Interview point:** "I check the architecture of the image, not just that it builds."

## 3. Non-root user given by name

**What happened:** `CreateContainerConfigError: image has non-numeric user (app), cannot verify user is non-root`.

**Why:** with `runAsNonRoot: true`, Kubernetes must confirm the user isn't root. It can't do that for a user name, only for a number.

**Fix:** the pod sets `runAsUser: 10001`, and the image uses the same numeric ID.

## 4. A manifest change needs `apply`, not `rollout restart`

**What happened:** after merging the fix, `rollout restart` still ran the old pod spec.

**Why:** `rollout restart` restarts pods with the spec already in the cluster. Only `kubectl apply` loads a changed manifest.

## 5. The prod overlay still pointed at the laptop image

**What happened:** prod pods failed with `pull access denied` for `docker-minikube-ai-review:dev`.

**Why:** the Mac had applied the old overlay before the merge. Pull the latest `develop` and apply again.

**Fix:** prod pins an exact image tag, `sha-<commit>`, that CI published. Dev follows the moving `develop` tag.

## 60-second talking point

"The first deploy used a laptop build, and CI didn't check it. I moved the build into CI, which pushes to GHCR. Minikube pulls that image, so dev and prod run what CI tested. Getting there surfaced three real problems: a CPU-architecture mismatch, a non-root user given by name, and a manifest that needed `apply` rather than a restart. Each one is now a documented fix, and prod pins an exact image tag."
