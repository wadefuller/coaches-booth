#!/bin/bash
# Daily warehouse refresh, run by launchd (com.wadefuller.nflverse-qa.refresh).
# Separate from weekly_run on purpose: nothing there depends on this.
set -uo pipefail
ROOT="${NFL_STACK_ROOT:-/Users/wadefuller/Projects/R}"
echo "=== $(date '+%Y-%m-%d %H:%M:%S') refresh"
bash "$ROOT/shared/busy.sh" --wait || exit 1
"$ROOT/nflverse_qa/.venv/bin/nflverse-qa" refresh
rc=$?
echo "=== exit $rc"
exit $rc
