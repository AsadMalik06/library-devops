#!/usr/bin/env bash
# Usage: cleanup.sh <dockerhub-user>
set -uo pipefail
cd "$(dirname "$0")/.."
kubectl delete namespace monitoring library --ignore-not-found --timeout=180s
kubectl delete pv library-pv --ignore-not-found
kubectl delete clusterrole,clusterrolebinding library-prometheus library-ksm --ignore-not-found
minikube ssh -- sudo rm -rf /data/library-db
docker compose -f docker-compose.test.yml --profile test down -v --remove-orphans
for s in web catalog loans; do
    docker images --format '{{.Repository}}:{{.Tag}}' "$1/library-$s" | xargs -r docker rmi -f
done
minikube image ls | grep "library-" | while read -r image; do
    minikube image rm "$image" || true
done
docker image prune -f
echo "Cleanup finished"
