#!/bin/bash
# Push one advice file to each branch that needs it. Never forces; a rejected push is retried once on the new tip.
S="."; cd "$S/tess-lead-view" || exit 1
T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
cp ADVICE.md "$S/advice-new.md"; git checkout -q -- ADVICE.md
put() {  # branch, source file, target path, message
  for try in 1 2; do
    git fetch -q origin; git checkout -q --detach "origin/$1" || return 1
    mkdir -p "$(dirname "$3")"; cp "$2" "$3"; git add "$3"; git commit -q -m "$4" -m "$T" 2>/dev/null
    git push -q origin "HEAD:refs/heads/$1" 2>/dev/null && { git log -1 --format="$1 %h %s"; git diff --stat HEAD~1 HEAD | tail -1; return 0; }
  done; echo "$1: PUSH FAILED"
}
if [ "$(git log -1 --format=%h origin/lead -- ADVICE.md)" = eef1340 ]; then
  put lead "$S/advice-new.md" ADVICE.md "ADVICE.md: second outside review, fixes needed before READY"
else echo "ADVICE.md changed on lead since I read it: not pushed"; fi
put survey-c "$S/note-c.md" tools/c/NOTE-FOR-C-frame.md "For worker C: from_peak.py builds the path in the wrong frame" &&
put survey-b "$S/note-b.md" tools/b/NOTE-FOR-B-ztf.md "For worker B: observatory positions and radial speed in the ZTF check"
put gaia "$S/note-gaia.md" ADVICE-GAIA.md "Corrections to the Gaia task: speed rule and gate G2"
git fetch -q origin; git checkout -q --detach origin/lead
