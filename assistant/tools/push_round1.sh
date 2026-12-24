#!/bin/bash
# Claims list to main; the note on backward orbits (with the test script) to lead; a reply to the checker. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
cd "$S/tess-moving-objects" || exit 1
git add CLAIMS.md; git commit -q -m "Claims: corrections after the checker's first rounds, new statements" -m "$T"; git push -q origin main; git log -1 --format='main %h %s' origin/main
cd "$S/tess-lead-view" || exit 1
send() {  # branch, message; the function named in $3 puts the files in place
  for try in 1 2 3; do
    git fetch -q origin; git checkout -q --detach "origin/$1" || return 1
    $3; git commit -q -m "$2" -m "$T"
    git push -q origin "HEAD:refs/heads/$1" 2>/dev/null && { git log -1 --format="$1 %h %s"; return 0; }
  done; echo "$1: PUSH FAILED"
}
f_lead() { cat "$S/note-retro.md" >> ADVICE.md; mkdir -p tools; cp "$S/retro_test.py" tools/retro_test.py; git add ADVICE.md tools/retro_test.py; }
f_checker() { cp "$S/note-checker.md" NOTE-FOR-CHECKER.md; git add NOTE-FOR-CHECKER.md; }
send lead "Backward orbits: wording, a small injection set, and the orbit fits" f_lead
send checker "Reply to the checker: what I confirmed and one point to check again" f_checker
git fetch -q origin; git checkout -q --detach origin/lead
