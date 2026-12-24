#!/bin/bash
# Checker round 8: corrected claims to main, tests asked of lead, reply to the checker. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
cd "$S/tess-moving-objects" || exit 1
git add CLAIMS.md; git commit -q -m "Claims 40 to 42: corrections after the checker's round 8" -m "$T"; git push -q origin main; git fetch -q origin; git log -1 --format='main %h %s' origin/main
cd "$S/tess-lead-view" || exit 1
add() { # branch, target file, note file, message
  for try in 1 2 3; do
    git fetch -q origin; git checkout -q --detach "origin/$1" || return 1
    cat "$S/$3" >> "$2"; git add "$2"; git commit -q -m "$4" -m "$T"
    git push -q origin "HEAD:refs/heads/$1" 2>/dev/null && { git log -1 --format="$1 %h %s"; return 0; }
    echo "$1: try $try rejected"
  done
}
add lead ADVICE.md note-lead-r8.md "Peak 3: rule for a linked candidate not met on file yet; three tests"
add checker NOTE-FOR-CHECKER.md note-checker-r8.md "Reply to rounds 7 and 8"
git fetch -q origin; git checkout -q --detach origin/lead
