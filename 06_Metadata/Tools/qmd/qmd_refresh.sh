#!/bin/bash
# Refresh this vault's own QMD index (`--index astro`): update, then embed.
#
#   qmd_refresh.sh start   always refreshes (SessionStart: catches edits made in
#                          Obsidian, git pulls and deletions)
#   qmd_refresh.sh stop    refreshes only if a note changed since the last
#                          success (Stop: runs after every turn)
#
# Called by the hooks in .claude/settings.json. Not a launchd job: macOS denies
# launchd agents access to ~/Documents.
#
# Silent on success. A failure is logged, printed, and leaves the stamp alone,
# so the next run tries again.

MODE="${1:-start}"
VAULT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)" || exit 1
CACHE="${QMD_REFRESH_CACHE:-$HOME/.cache/qmd}"
STAMP="$CACHE/astro_refresh.stamp"
LOG="$CACHE/astro_refresh.log"
export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"
unset NODE_OPTIONS   # breaks Node command-line tools

fail() {
  echo "$(date '+%F %T') [$MODE] FAILED: $1" >> "$LOG"
  echo "QMD astro index NOT refreshed: $1. Searches may miss recent notes. Log: $LOG"
  exit 1
}

mkdir -p "$CACHE" || { echo "QMD astro index NOT refreshed: cannot create $CACHE"; exit 1; }

# One refresh at a time: re-run self under a lock (lockf exits 75 on timeout).
if [ -z "$QMD_REFRESH_LOCKED" ]; then
  QMD_REFRESH_LOCKED=1 /usr/bin/lockf -s -k -t 40 "$CACHE/astro_refresh.lock" /bin/bash "${BASH_SOURCE[0]}" "$MODE"
  rc=$?
  [ "$rc" -eq 75 ] && fail "another refresh held the lock for 40 s"
  [ "$rc" -gt 1 ] && fail "lockf or the shell exited $rc"
  exit "$rc"
fi

if [ "$MODE" = "stop" ] && [ -f "$STAMP" ]; then
  # Session exports change every turn; they wait for the next SessionStart.
  changed=$(find "$VAULT" \( -name .git -o -name Claude-Sessions \) -prune -o \
    -name '*.md' -newer "$STAMP" -print) || fail "could not scan the vault for changes"
  [ -z "$changed" ] && exit 0
fi

# Stamp the START time, so a note edited during the refresh is seen next time.
touch "$STAMP.new" || fail "cannot write $STAMP.new"

for step in update embed; do
  out=$(qmd --index astro "$step" 2>&1)
  rc=$?
  if [ "$rc" -ne 0 ]; then
    printf '%s\n' "$out" | tail -20 >> "$LOG"
    fail "qmd $step exited $rc"
  fi
done

mv "$STAMP.new" "$STAMP" || fail "cannot write $STAMP"
echo "$(date '+%F %T') [$MODE] ok" >> "$LOG"
