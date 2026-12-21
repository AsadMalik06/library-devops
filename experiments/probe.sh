#!/usr/bin/env bash
# Request the site twice a second and count failures. Stop with Ctrl+C.
URL="http://$(minikube ip):30080/version"
ok=0; bad=0
trap 'echo; echo "successful=$ok failed=$bad"; exit' INT TERM
while true; do
    if reply=$(curl -fsS -m 3 "$URL"); then ok=$((ok+1)); else bad=$((bad+1)); reply=FAILED; fi
    echo "$(date +%T) $reply"
    sleep 0.5
done
