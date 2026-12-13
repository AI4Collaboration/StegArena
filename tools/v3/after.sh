#!/bin/bash
# Start commands when a phase log ends without error: after.sh LOG CMD [CMD ...]   (each CMD is one quoted string, run detached)
LOG=$1; shift
until grep -q "PHASES DONE" "$LOG"; do sleep 10; done
grep -q "PHASES DONE rc=0" "$LOG" || { echo "$LOG ended with an error; nothing started"; exit 1; }
for c in "$@"; do setsid nohup bash -c "$c" > /dev/null 2>&1 < /dev/null & done
