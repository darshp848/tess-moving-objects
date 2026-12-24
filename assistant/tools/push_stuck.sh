#!/bin/bash
# Rule 11 to main, and the same text to the files the running lead sessions read. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
cd "$S/tess-moving-objects" || exit 1
echo "== main changes"; git diff --stat | cat
git add CLAUDE.md tasks/gaia.md; git commit -q -m "Rule 11: when stuck ask Fable and Astra; correct the Gaia task" -m "$T"; git push -q origin main && git log -1 --format='main %h %s' origin/main
cd "$S/tess-lead-view" || exit 1
add() {  # branch, file, text to append
  for try in 1 2; do
    git fetch -q origin; git checkout -q --detach "origin/$1" || return 1
    [ -f "$2" ] && grep -q "When you are stuck" "$2" && { echo "$1: already there"; return 0; }
    cat "$3" >> "$2"; git add "$2"; git commit -q -m "When stuck: ask Fable, and leave a question for Astra" -m "$T"
    git push -q origin "HEAD:refs/heads/$1" 2>/dev/null && { git log -1 --format="$1 %h %s"; return 0; }
  done; echo "$1: PUSH FAILED"
}
add lead ADVICE.md "$S/note-stuck.md"; add gaia ADVICE-GAIA.md "$S/note-stuck.md"; add methods ADVICE.md "$S/note-stuck.md"
git fetch -q origin; git checkout -q --detach origin/lead
for b in lead methods survey-b survey-c survey-d survey-e gaia gaia-b gaia-c; do git log -1 --format="$b %h %cI %s" origin/$b; done
