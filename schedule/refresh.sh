#!/bin/bash
# Daily warehouse refresh, run by launchd (com.wadefuller.nflverse-qa.refresh).
# Separate from weekly_run on purpose: nothing there depends on this.
set -uo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUSY="${NFL_STACK_ROOT:-$REPO/..}/shared/busy.sh"
echo "=== $(date '+%Y-%m-%d %H:%M:%S') refresh"
# Only exists inside the larger project: wait for its heavy jobs to finish.
if [ -f "$BUSY" ]; then bash "$BUSY" --wait || exit 1; fi
"$REPO/.venv/bin/nflverse-qa" refresh
rc=$?
echo "=== exit $rc"
exit $rc
