#!/bin/bash
# Tell the two running lead sessions about the checker. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
cd "$S/tess-lead-view" || exit 1
N='
## A checker is running (owner request, 09:40 UTC)
A Sonnet session tests statements by every session against the sources and writes `CORRECTIONS.md` on branch `checker`. Read `git show origin/checker:CORRECTIONS.md` about once an hour and before your final report. It can be wrong too: if you disagree, write why. The owner does not know the terms of this field, so explain each special word in the final report in plain words, or link `GLOSSARY.md` there. This is rule 12 in `CLAUDE.md` on `main`.'
add() {
  for try in 1 2; do
    git fetch -q origin; git checkout -q --detach "origin/$1" || return 1
    printf '%s\n' "$N" >> "$2"; git add "$2"; git commit -q -m "A checker session tests our statements: read CORRECTIONS.md" -m "$T"
    git push -q origin "HEAD:refs/heads/$1" 2>/dev/null && { git log -1 --format="$1 %h %s"; return 0; }
  done; echo "$1: PUSH FAILED"
}
add lead ADVICE.md; add gaia ADVICE-GAIA.md
git fetch -q origin; git checkout -q --detach origin/lead; git log --format='lead %h %cI %s' -5 origin/lead; git log --format='gaia %h %cI %s' -3 origin/gaia; git ls-tree --name-only origin/lead | grep -E "READY|REPORT"
