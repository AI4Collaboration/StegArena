#!/bin/bash
# Create the isolated agent network and its gateway forwarder (idempotent).
set -euo pipefail
HOST=lmportal.iefbr14.xyz; NET=sa3-agents; IMG=${STEGARENA_IMAGE:-stegarena-runtime:debian12-uv0.13.7-agents-r3}
CODE=$(cd "$(dirname "$0")/../.." && pwd)
IPS=$(getent ahostsv4 $HOST | awk '{print $1}' | sort -u | paste -sd, -)
[ -n "$IPS" ] || { echo "cannot resolve $HOST" >&2; exit 1; }
docker network inspect $NET >/dev/null 2>&1 || docker network create --internal $NET >/dev/null
docker rm -f sa3-gateway >/dev/null 2>&1 || true
docker run -d --init --restart unless-stopped --name sa3-gateway --memory 512m \
  -v "$CODE/tools/v3/gateway_forward.py:/fwd.py:ro" $IMG python /fwd.py "$IPS" >/dev/null
docker network connect --alias $HOST $NET sa3-gateway
echo "network $NET up, gateway $IPS"
