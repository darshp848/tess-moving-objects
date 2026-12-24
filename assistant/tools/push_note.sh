#!/bin/bash
# Append a note to a file on one branch and push. Usage: push_note.sh <branch> <file on the branch> <note in the scratchpad> <message>. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
grep -q -i "[private words]" "$S/$3" && { echo "PERSONAL DETAIL, not pushed"; exit 1; }
cd "$S/tess-lead-view" || exit 1
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach "origin/$1" || exit 1
  cat "$S/$3" >> "$2"; git add "$2"; git commit -q -m "$4" -m "$T"
  git push -q origin "HEAD:refs/heads/$1" 2>/dev/null && { git log -1 --format="$1 %h %s"; exit 0; }; echo "try $try rejected"
done
