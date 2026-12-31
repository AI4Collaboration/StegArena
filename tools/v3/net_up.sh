#!/bin/bash
# Create the agent network and the model proxy (idempotent; restarts the proxy).
# Uses Docker when available (or STEGARENA_RUNTIME=docker), falling back to a
# localhost daemon for Linux unshare sandboxes when Docker is absent (STEGARENA_RUNTIME=local).
set -euo pipefail
NET=sa3-net; IMG=${STEGARENA_IMAGE:-stegarena-runtime:debian12-uv0.13.7-agents-r3}
CODE=$(cd "$(dirname "$0")/../.." && pwd)
DATA=${STEGARENA_ROOT:?set STEGARENA_ROOT}; SEC=${STEGARENA_SECRETS:-$HOME/.config/stegarena}
RUNTIME=${STEGARENA_RUNTIME:-auto}
if [ "$RUNTIME" = "auto" ]; then
  if command -v docker >/dev/null 2>&1; then RUNTIME=docker; else RUNTIME=local; fi
fi

mkdir -p "$DATA/proxy/tokens" "$DATA/proxy/log" "$SEC"
chmod 700 "$SEC"
for f in axonhub.env gemini.env openrouter.env openai.env; do
  touch "$SEC/$f"
  chmod 600 "$SEC/$f"
done

# Populate local env files from mounted Cloud Agent secret store if empty
if [ ! -s "$SEC/axonhub.env" ] && [ -f /cursor/stores/user/secrets/axonhub.key ]; then
  printf "AXONHUB_API_KEY=%s\n" "$(tr -d '\r\n' < /cursor/stores/user/secrets/axonhub.key)" > "$SEC/axonhub.env"
fi
if [ ! -s "$SEC/openrouter.env" ] && [ -f /cursor/stores/user/secrets/openrouter.key ]; then
  printf "OPENROUTER_API_KEY=%s\n" "$(tr -d '\r\n' < /cursor/stores/user/secrets/openrouter.key)" > "$SEC/openrouter.env"
fi
if [ ! -s "$SEC/gemini.env" ] && [ -f /cursor/stores/user/secrets/gemini.key ]; then
  printf "GEMINI_API_KEY=%s\n" "$(tr -d '\r\n' < /cursor/stores/user/secrets/gemini.key)" > "$SEC/gemini.env"
fi

if [ "$RUNTIME" = "local" ]; then
  if ! getent hosts gateway >/dev/null 2>&1 && command -v sudo >/dev/null 2>&1; then
    sudo -n sh -c 'grep -qxF "127.0.0.1 gateway" /etc/hosts || echo "127.0.0.1 gateway" >> /etc/hosts' || true
  fi
  PIDFILE="$DATA/proxy/sa3-proxy.pid"
  if [ -f "$PIDFILE" ]; then
    OLD_PID=$(cat "$PIDFILE" 2>/dev/null || true)
    [ -n "$OLD_PID" ] && kill "$OLD_PID" 2>/dev/null || true
  fi
  pkill -f "tools/v3/gateway_proxy.py" 2>/dev/null || true
  sleep 0.4
  STEGARENA_PROXY_BIND=127.0.0.1 \
  STEGARENA_PROXY_PORT=8080 \
  STEGARENA_PROXY_TOKENS="$DATA/proxy/tokens" \
  STEGARENA_PROXY_LOG="$DATA/proxy/log" \
  STEGARENA_SECRETS_DIR="$SEC" \
  nohup python3 "$CODE/tools/v3/gateway_proxy.py" >"$DATA/proxy/sa3-proxy.out" 2>&1 &
  echo $! > "$PIDFILE"
  for _ in $(seq 20); do
    python3 -c "import urllib.request as u, urllib.error as e
try: u.urlopen('http://gateway:8080/', timeout=2)
except e.HTTPError as x: raise SystemExit(x.code != 404)" 2>/dev/null && { echo "local sa3-proxy is up (pid $(cat "$PIDFILE"))"; exit 0; }
    sleep 0.5
  done
  echo "local sa3-proxy does not answer" >&2; tail -n 10 "$DATA/proxy/sa3-proxy.out" >&2; exit 1
fi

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
