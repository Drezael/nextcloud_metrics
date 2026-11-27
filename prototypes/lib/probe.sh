#!/bin/bash
# Fuehrt eine Probe in einem Labor-Container als www-data aus und gibt das JSON-Ergebnis aus.
# Aufruf: probe.sh <container> <probe-pfad-unter-/probe> [ENV=WERT ...]
set -uo pipefail
c=$1; p=$2; shift 2
out=/tmp/ncm-$(date +%s%N)-$RANDOM.json
envs=(-e "NCM_OUT=$out")
for kv in "$@"; do envs+=(-e "$kv"); done
docker exec -u www-data "${envs[@]}" "$c" php "/probe/$p" >/dev/null 2>&1
rc=$?
docker exec "$c" cat "$out" 2>/dev/null || echo "{\"ok\":false,\"error\":\"no output\",\"rc\":$rc}"
docker exec "$c" rm -f "$out" >/dev/null 2>&1
