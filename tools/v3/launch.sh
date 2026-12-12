#!/bin/bash
# Run a sequence of phases detached: launch.sh SET "phase phase ..." [extra args]
# Log: $STEGARENA_ROOT/../logs/<set>-<first phase>.log ; last line is "PHASES DONE rc=N".
cd "$(dirname "$0")/../.."
export STEGARENA_ROOT=${STEGARENA_ROOT:-/home/alice/Playground/stegarena-v3/data} STEGARENA_PROVIDER=axonhub
SET=$1; PHASES=$2; shift 2
LOG=$STEGARENA_ROOT/../logs/$SET-${PHASES%% *}.log
{ rc=0; for p in $PHASES; do echo "== $p"; python3 tools/v3/run.py "$p" --set "$SET" "$@" || { rc=$?; break; }; done; echo "PHASES DONE rc=$rc"; } > "$LOG" 2>&1
