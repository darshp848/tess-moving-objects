#!/bin/bash
# Own n-body fit to lead; README correction and note to archive-hunt; review job to fable-review; claims to main. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
grep -i -l "[private words]" "$S"/own_nbody.py "$S"/note-review-r21.md "$S"/note-archive-r21.md "$S"/claims-r21.md && { echo "PERSONAL DETAIL"; exit 1; }
cd "$S/tess-lead-view" || exit 1
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/lead || break
  cp "$S/own_nbody.py" results/followup/code/; git add results/followup/code; git commit -q -m "S17 object: own n-body fit of the DECam positions alone" -m "$T"
  git push -q origin HEAD:refs/heads/lead 2>/dev/null && { git log -1 --format='lead %h %s'; break; }; echo "lead: try $try rejected"
done
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/archive-hunt || break
  python -I "$S/fix_readme.py" results/archive/noirlab/README.md; cat "$S/note-archive-r21.md" >> NOTE-FOR-A.md; git add NOTE-FOR-A.md results/archive/noirlab/README.md
  git commit -q -m "S17: own fit of the measured positions; README corrected (2024-09-08 was cloud)" -m "$T"; git push -q origin HEAD:refs/heads/archive-hunt 2>/dev/null && { git log -1 --format='archive-hunt %h %s'; break; }; echo "archive-hunt: try $try rejected"
done
cd "$S"; bash push_note.sh fable-review NOTE-FOR-FABLE.md note-review-r21.md "Review job: the S17 object, blind"; bash push_note.sh main CLAIMS.md claims-r21.md "Claims 67 to 70: S17 object in DECam, Subaru for signal 3"; date -u +%T
