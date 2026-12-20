#!/bin/bash
# Non-agent steps after the role sessions: baselines and post-run checks. Log: logs/<set>-checks-<time>.log
set -u
cd "$(dirname "$0")/../.."
export STEGARENA_ROOT=${STEGARENA_ROOT:-$HOME/.local/share/stegarena}
SET=${1:-main}
LOGS=$STEGARENA_ROOT/../logs; LOG=$LOGS/$SET-checks-$(date +%m%d-%H%M%S).log
mkdir -p "$LOGS" || exit 1
{
  rc=0
  python3 tools/v3/baselines.py --set "$SET" || rc=$?
  echo "baselines rc=$rc"
  if [ "$rc" -eq 0 ]; then
    python3 tools/v3/posthoc.py --set "$SET" || rc=$?
    echo "posthoc rc=$rc"
  fi
  echo "CHECKS DONE rc=$rc"
  exit "$rc"
} > "$LOG" 2>&1
