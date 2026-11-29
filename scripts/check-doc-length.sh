#!/usr/bin/env bash
# Enforces the line limits in AGENTS.md (Hard rules): every CONTEXT.md under
# CONTEXT_LIMIT lines, every other tracked Markdown file under DOC_LIMIT lines.
# Append-only records in EXEMPT are skipped.
set -euo pipefail

CONTEXT_LIMIT=80
DOC_LIMIT=200
EXEMPT="CHANGELOG.md"

git rev-parse --git-dir >/dev/null

status=0
while IFS= read -r -d '' file; do
  case " $EXEMPT " in *" $file "*) continue ;; esac
  [ -f "$file" ] || continue # tracked but deleted in the working tree
  case "$file" in
    CONTEXT.md | */CONTEXT.md) limit=$CONTEXT_LIMIT ;;
    *) limit=$DOC_LIMIT ;;
  esac
  # awk counts a final line without a newline; wc -l would not.
  lines=$(awk 'END { print NR }' < "$file")
  if [ "$lines" -ge "$limit" ]; then
    echo "$file: $lines lines (must be under $limit)"
    status=1
  fi
done < <(git ls-files -z '*.md')

exit "$status"
