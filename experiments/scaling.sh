#!/usr/bin/env bash
# Same load twice: first without autoscaling, then with it. About 20 minutes.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p results
[ -d .locust ] || { python3 -m venv .locust && .locust/bin/pip install -q locust==2.32.4; }
URL="http://$(minikube ip):30080"

run() {
    ( while true; do
        date +%T
        kubectl -n library get hpa --no-headers 2>/dev/null || echo "no HPA"
        kubectl -n library get deploy web catalog --no-headers
        sleep 20
      done ) > "results/$1-replicas.txt" &
    watcher=$!
    .locust/bin/locust -f loadtest/locustfile.py --headless -H "$URL" \
        --csv "results/$1" --html "results/$1.html" || true
    kill "$watcher"
}

if [ "${1:-}" = "optimized" ]; then
    # corrective action: give each web pod more CPU, then repeat the same load
    kubectl apply -f k8s/hpa.yaml
    kubectl -n library set resources deploy/web -c web --limits=cpu=600m
    kubectl -n library rollout status deploy/web
    sleep 90
    run optimized
    echo "Compare results/with-hpa.html with results/optimized.html"
    exit 0
fi

kubectl delete -f k8s/hpa.yaml --ignore-not-found
kubectl -n library scale deploy web catalog --replicas=2
kubectl -n library rollout status deploy/web
run without-hpa
sleep 60
kubectl apply -f k8s/hpa.yaml
sleep 60
run with-hpa
echo "Finished. Reports are in the results folder."
