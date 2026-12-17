#!/bin/bash
# Run a sequence of phases: launch.sh SET "phase phase ..." [extra args]
# Log: $STEGARENA_ROOT/../logs/<set>-<first phase>-<time>.log ; last line is "PHASES DONE rc=N".
# The path of the newest log is in logs/<set>-<first phase>.latest
cd "$(dirname "$0")/../.."
export STEGARENA_ROOT=${STEGARENA_ROOT:-/home/alice/Playground/stegarena-v3/data} STEGARENA_PROVIDER=axonhub
SET=$1; PHASES=$2; shift 2
LOGS=$STEGARENA_ROOT/../logs; LOG=$LOGS/$SET-${PHASES%% *}-$(date +%m%d-%H%M%S).log
mkdir -p "$LOGS" || exit 1
echo "$LOG" > "$LOGS/$SET-${PHASES%% *}.latest"
{ rc=0; for p in $PHASES; do echo "== $p"; python3 tools/v3/run.py "$p" --set "$SET" "$@" || { rc=$?; break; }; done; echo "PHASES DONE rc=$rc"; exit "$rc"; } > "$LOG" 2>&1
