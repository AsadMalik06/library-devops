#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
kubectl apply -f monitoring/prometheus.yaml -f monitoring/kube-state-metrics.yaml
printf '%s' "$GRAFANA_PASSWORD" | kubectl -n monitoring create secret generic grafana-secret \
    --from-file=password=/dev/stdin --dry-run=client -o yaml | kubectl apply -f -
kubectl -n monitoring create configmap grafana-dashboards --from-file=monitoring/dashboard.json \
    --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -f monitoring/grafana.yaml
for d in prometheus kube-state-metrics grafana; do
    kubectl -n monitoring rollout status "deploy/$d" --timeout=300s
done
