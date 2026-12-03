#!/usr/bin/env bash
# SessionStart hook: print docs/session-notes.md so it enters Claude's context.
# Safe if the file is missing; never fails the session.
set -u
root="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"
notes="$root/docs/session-notes.md"
if [ -f "$notes" ]; then
  echo "=== AI ACTION session notes (docs/session-notes.md) ==="
  cat "$notes"
else
  echo "No session notes yet (docs/session-notes.md not found)."
fi
exit 0
