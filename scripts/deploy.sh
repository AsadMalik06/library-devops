#!/usr/bin/env bash
# Usage: DB_PASSWORD=... deploy.sh <dockerhub-user> <tag>
set -euo pipefail
cd "$(dirname "$0")/.."
kubectl apply -f k8s/namespace.yaml
printf '%s' "$DB_PASSWORD" | kubectl -n library create secret generic db-secret \
    --from-file=password=/dev/stdin --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f k8s/postgres.yaml
kubectl -n library rollout status deploy/postgres --timeout=300s
for s in catalog loans web; do
    sed -e "s/__USER__/$1/" -e "s/__TAG__/$2/" "k8s/$s.yaml" | kubectl apply -f -
done
kubectl apply -f k8s/hpa.yaml
for s in catalog loans web; do
    kubectl -n library rollout status "deploy/$s" --timeout=300s
done
curl -fsS --retry 15 --retry-delay 4 --retry-all-errors "http://$(minikube ip):30080/" >/dev/null
echo "Web application is reachable"
for check in web:5000/healthz catalog:5001/readyz loans:5002/readyz; do
    kubectl -n library exec deploy/web -- python -c \
        "import urllib.request as u; print('$check ->', u.urlopen('http://$check', timeout=10).read().decode().strip())"
done
kubectl -n library get deploy,pods,svc,hpa,pvc
kubectl get pv
