#!/bin/bash
# Round 9: claims to main, notes and two check scripts to lead, note to the checker. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
cd "$S/tess-moving-objects" || exit 1
git add CLAIMS.md; git commit -q -m "Claims 43 to 47: signal 3 confirmed from the ground, Sector 2 signal" -m "$T"; git push -q origin main; git fetch -q origin; git log -1 --format='main %h %s' origin/main
cd "$S/tess-lead-view" || exit 1
add() { # branch, target file, note file, message, scripts for tools/
  for try in 1 2 3; do
    git fetch -q origin; git checkout -q --detach "origin/$1" || return 1
    cat "$S/$3" >> "$2"; git add "$2"
    for f in $5; do cp "$S/$f" tools/ && git add "tools/$f"; done
    git commit -q -m "$4" -m "$T"
    git push -q origin "HEAD:refs/heads/$1" 2>/dev/null && { git log -1 --format="$1 %h %s"; return 0; }
    echo "$1: try $try rejected"
  done
}
add lead ADVICE.md note-lead-r9.md "Peak 3 record fixes and private draft; Sector 2 signal not in JPL; peak 4 against 2000 YQ142" "known_check3.py comet_check.py"
add checker NOTE-FOR-CHECKER.md note-checker-r9.md "Next for the checker: Sector 2 signal, claims 43 to 47" ""
git fetch -q origin; git checkout -q --detach origin/lead
