# Kubernetes Self-Healing Demo

A portfolio proof-of-concept showing Kubernetes liveness-probe recovery for an unhealthy application.

## Architecture

Client -> Flask application (3 replicas) -> `/healthz` liveness probe -> kubelet restarts only the failed container -> readiness probe gates traffic.

This demo intentionally uses a simulated unhealthy health endpoint. In a real service, health checks should measure a meaningful ability to serve requests and should not fail merely because an optional dependency is briefly unavailable.

## Prerequisites

- Docker Desktop (or Docker Engine)
- `kubectl`
- Kind
- `curl`

## Run locally (Windows PowerShell)

```powershell
kind create cluster --name self-healing
docker build -t self-healing-demo:1.0 .
kind load docker-image self-healing-demo:1.0 --name self-healing
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/deployment.yaml
kubectl -n self-healing-demo rollout status deployment/self-healing-demo
kubectl -n self-healing-demo get pods -o wide
```

## Trigger a simulated hang

Open a port-forward:

```powershell
kubectl -n self-healing-demo port-forward svc/self-healing-demo 8080:80
```

In another terminal, trigger a 7-minute unhealthy period:

```powershell
curl.exe -X POST "http://localhost:8080/simulate-hang?seconds=420"
```

The Service may route the request to any replica. To test deterministically, select a pod and port-forward directly:

```powershell
kubectl -n self-healing-demo get pods
kubectl -n self-healing-demo port-forward pod/<POD_NAME> 8080:8080
curl.exe -X POST "http://localhost:8080/simulate-hang?seconds=420"
```

Observe recovery:

```powershell
kubectl -n self-healing-demo get pods -w
kubectl -n self-healing-demo describe pod <POD_NAME>
kubectl -n self-healing-demo get events --sort-by=.lastTimestamp
```

Expected: after consecutive liveness failures, Kubernetes restarts the container in the same Pod. `RESTARTS` increases; the Deployment maintains three replicas. A container restart is not necessarily a Pod replacement.

## Clean up

```powershell
kubectl delete namespace self-healing-demo
kind delete cluster --name self-healing
```

## Important limitations

- This is a demo, not the production policy engine described in Project 2.
- The liveness probe detects the simulated unhealthy condition; it does not implement the three-restarts-per-day budget or PagerDuty escalation.
- Do not use an aggressive liveness probe for slow startup or transient dependency outages. Tune startup, readiness, and liveness separately.
- For production, use durable event deduplication, workload-scoped rate limits, RBAC least privilege, audit logs, and a human-approved pilot.

## Suggested GitHub evidence

Add architecture diagram, terminal screenshots showing healthy state / induced hang / restart count / recovered state, a short demo video, and a test-results table. Never commit production logs, tokens, customer data, or PagerDuty keys.
