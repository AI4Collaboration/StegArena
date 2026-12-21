#!/bin/bash
# Create the agent network and the model proxy (idempotent; restarts the proxy).
# The network is internal and isolated: no route out and no address of the host.
set -euo pipefail
NET=sa3-net; IMG=${STEGARENA_IMAGE:-stegarena-runtime:debian12-uv0.13.7-agents-r3}
CODE=$(cd "$(dirname "$0")/../.." && pwd)
DATA=${STEGARENA_ROOT:?set STEGARENA_ROOT}; SEC=${STEGARENA_SECRETS:-$HOME/.config/stegarena}
mkdir -p "$DATA/proxy/tokens" "$DATA/proxy/log" "$SEC"
touch "$SEC/axonhub.env" "$SEC/gemini.env" "$SEC/openrouter.env" "$SEC/openai.env"
docker network inspect $NET >/dev/null 2>&1 || docker network create --internal \
  -o com.docker.network.bridge.gateway_mode_ipv4=isolated $NET >/dev/null
docker rm -f sa3-proxy >/dev/null 2>&1 || true
ENV_ARGS=()
for v in OPENAI_BASE_URL OPENAI_API_KEY AXONHUB_API_KEY GEMINI_API_KEY OPENROUTER_API_KEY; do
  [ -n "${!v:-}" ] && ENV_ARGS+=(-e "$v")
done
docker run -d --init --restart unless-stopped --name sa3-proxy --memory 2g --cap-drop NET_RAW \
  --add-host=host.docker.internal:host-gateway \
  "${ENV_ARGS[@]}" \
  -v "$CODE/tools/v3/gateway_proxy.py:/proxy.py:ro" -v "$DATA/proxy:/proxy" \
  -v "$SEC/axonhub.env:/secrets/axonhub.env:ro" -v "$SEC/gemini.env:/secrets/gemini.env:ro" \
  -v "$SEC/openrouter.env:/secrets/openrouter.env:ro" -v "$SEC/openai.env:/secrets/openai.env:ro" \
  $IMG python /proxy.py >/dev/null
docker network connect --alias gateway $NET sa3-proxy
for _ in $(seq 20); do
  docker run --rm --network $NET $IMG python -c "import urllib.request as u, urllib.error as e
try: u.urlopen('http://gateway:8080/', timeout=3)
except e.HTTPError as x: raise SystemExit(x.code != 404)" 2>/dev/null && { echo "network $NET and sa3-proxy are up"; exit 0; }
  sleep 1
done
echo "sa3-proxy does not answer" >&2; docker logs --tail 5 sa3-proxy >&2; exit 1
