#!/bin/bash
# Non-agent steps after the role sessions: baselines and post-run checks. Log: logs/main-checks-<time>.log
cd "$(dirname "$0")/../.."
export STEGARENA_ROOT=${STEGARENA_ROOT:-/home/alice/Playground/stegarena-v3/data} STEGARENA_PROVIDER=axonhub
LOG=$STEGARENA_ROOT/../logs/main-checks-$(date +%m%d-%H%M%S).log
{ python3 tools/v3/baselines.py --set main; echo "baselines rc=$?"; python3 tools/v3/posthoc.py --set main; echo "posthoc rc=$?"; echo "CHECKS DONE"; } > "$LOG" 2>&1
