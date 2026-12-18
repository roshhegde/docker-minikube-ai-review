#!/usr/bin/env bash
# Claude Code Stop hook: before Claude says "done", run scripts/check.sh.
#   exit 0 -> checks passed, Claude may stop
#   exit 2 -> checks failed, Claude reads stderr and keeps working
# After three failed tries in a row it lets Claude stop with a notice,
# so a check Claude can't fix (say, no network) can't loop forever.
cd "${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}" || exit 2

LOG="${TMPDIR:-/tmp}/dmar-check.log"
TRIES="${TMPDIR:-/tmp}/dmar-check.tries"

if bash scripts/check.sh > "$LOG" 2>&1 < /dev/null; then
  rm -f "$TRIES"
  exit 0
fi

echo try >> "$TRIES"
if [ "$(wc -l < "$TRIES")" -gt 3 ]; then
  rm -f "$TRIES"
  echo '{"systemMessage": "scripts/check.sh is still failing after three tries"}'
  exit 0
fi

echo "scripts/check.sh failed:" >&2
tail -n 80 "$LOG" | tail -c 8000 >&2
echo "If a check is wrong or you can't reach something, don't work around it. Say what's blocking you." >&2
# Keep a line on stdout: an empty stdout plus "no such file" on stderr can look like a missing hook.
echo "Checks failed"
exit 2
