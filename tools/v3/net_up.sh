#!/bin/bash
# Create the isolated agent network and one forwarder per allowed API host (idempotent).
#   net_up.sh [axonhub] [gemini]      default: both
# A forwarder is recreated only when it is named, so a running experiment is not cut.
set -euo pipefail
NET=sa3-agents; IMG=${STEGARENA_IMAGE:-stegarena-runtime:debian12-uv0.13.7-agents-r3}
CODE=$(cd "$(dirname "$0")/../.." && pwd)
docker network inspect $NET >/dev/null 2>&1 || docker network create --internal $NET >/dev/null
for which in "${@:-axonhub gemini}"; do for w in $which; do
  case $w in
    axonhub) HOST=lmportal.iefbr14.xyz; NAME=sa3-gateway ;;
    gemini) HOST=generativelanguage.googleapis.com; NAME=sa3-gateway-gemini ;;
    *) echo "unknown API host name: $w" >&2; exit 2 ;;
  esac
  IPS=$(getent ahostsv4 $HOST | awk '{print $1}' | sort -u | paste -sd, -)
  [ -n "$IPS" ] || { echo "cannot resolve $HOST" >&2; exit 1; }
  docker rm -f $NAME >/dev/null 2>&1 || true
  docker run -d --init --restart unless-stopped --name $NAME --memory 512m \
    -v "$CODE/tools/v3/gateway_forward.py:/fwd.py:ro" $IMG python /fwd.py "$IPS" >/dev/null
  docker network connect --alias $HOST $NET $NAME
  echo "network $NET up, $HOST via $IPS"
done; done
