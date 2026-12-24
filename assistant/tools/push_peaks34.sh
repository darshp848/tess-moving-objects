#!/bin/bash
# Result of the MIT and JPL comparison to lead (with the script) and to main. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
cd "$S/tess-moving-objects" || exit 1
git add CLAIMS.md; git commit -q -m "Claims: signals 3 and 4 against MIT and JPL" -m "$T"; git push -q origin main; git log -1 --format='main %h %s' origin/main
cd "$S/tess-lead-view" || exit 1
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/lead || break
  cat "$S/note-peaks34.md" >> ADVICE.md; mkdir -p tools; cp "$S/sky_check2.py" tools/sky_check.py; git add ADVICE.md tools/sky_check.py
  git commit -q -m "Peaks 3 and 4: not MIT's published finds, not in JPL; ZTF test next" -m "$T"
  git push -q origin HEAD:refs/heads/lead 2>/dev/null && { git log -1 --format='lead %h %s'; break; }
  echo "lead: try $try rejected"
done
