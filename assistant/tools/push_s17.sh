#!/bin/bash
# Put the three S17 chips, their facts and the note on archive-hunt. Never forces. Refuses if a personal detail is in the text files.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; F=results/archive/noirlab
cd "$S" && python -I get_s17.py | tail -1; [ -s piece_s17/facts.json ] || { echo "no facts.json"; exit 1; }
grep -i -l "[private words]" s17_readme.md piece_s17/facts.json s17_plan.json && { echo "PERSONAL DETAIL"; exit 1; }
cd "$S/tess-lead-view" || exit 1
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/archive-hunt || break
  mkdir -p $F; cp "$S"/piece_s17/*.fits.fz "$S/piece_s17/facts.json" $F/; cp "$S/s17_readme.md" $F/README.md; cp "$S/s17_plan.json" $F/plan.json; git add -f $F
  git commit -q -m "S17 object: three DECam chips of 2023 and 2024 from NOIRLab, pixels not looked at" -m "$T"; git push -q origin HEAD:refs/heads/archive-hunt 2>/dev/null && { git log -1 --format='archive-hunt %h %s'; git ls-tree -l HEAD $F/ | cut -c50-; break; }; echo "try $try rejected"
done
date -u +%T
