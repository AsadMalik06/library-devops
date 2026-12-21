#!/usr/bin/env bash
# Kill one web pod and show that Kubernetes replaces it while the site keeps working.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p results
URL="http://$(minikube ip):30080/"
{
    echo "BEFORE"; kubectl -n library get pods -l app=web
    pod=$(kubectl -n library get pods -l app=web -o jsonpath='{.items[0].metadata.name}')
    echo "Deleting $pod"
    kubectl -n library delete pod "$pod" --wait=false
    ok=0; bad=0
    for _ in $(seq 1 60); do
        if curl -fsS -m 3 "$URL" >/dev/null; then ok=$((ok+1)); else bad=$((bad+1)); fi
        sleep 0.5
    done
    echo "AFTER"; kubectl -n library get pods -l app=web
    echo "Requests during recovery: successful=$ok failed=$bad"
} | tee results/fault-recovery.txt
