#!/bin/bash
# The one chip of the 2025 image to lead, with its note. Tells fable-review where it is. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; D=results/followup/peak3_2025
grep -q -i "[private words]" "$S/piece2025/README.md" && { echo "PERSONAL DETAIL"; exit 1; }
cd "$S/tess-lead-view" || exit 1
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/lead || break; mkdir -p $D; cp "$S/piece2025/README.md" "$S/piece2025/c4d_250601_032153_ooi_r_v1_ext18.fits.fz" $D/
  printf '\n## 12:35 UTC: the June 2025 chip is here\n`results/followup/peak3_2025/` holds the one chip that should show peak 3 (public file, fetched by the assistant with the owner'"'"'s approval). Nobody has looked at it. Please measure it by the rule in `peak3_prediction_2025.md` and push your number before reading the one from `fable-review`.\n' >> ADVICE.md
  git add -f $D ADVICE.md; git commit -q -m "Peak 3: the June 2025 DECam chip, pixels not looked at" -m "$T"; git push -q origin HEAD:refs/heads/lead 2>/dev/null && { git log -1 --format='lead %h %s'; break; }; echo "lead: try $try rejected"
done
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/fable-review || break
  printf '\n## 24 December 2026, 12:35 UTC: the June 2025 chip is on `lead`\nThe image your machine cannot fetch is in `results/followup/peak3_2025/` on `lead`, pixels not looked at. Please measure it with your own code by the rule in `peak3_prediction_2025.md`, push the number, and only then compare with the lead. Do this before peak 4: the owner is waiting for it.\n' >> NOTE-FOR-FABLE.md
  git add NOTE-FOR-FABLE.md; git commit -q -m "The June 2025 chip of peak 3 is on lead" -m "$T"; git push -q origin HEAD:refs/heads/fable-review 2>/dev/null && { git log -1 --format='fable-review %h %s'; break; }; echo "review: try $try rejected"
done
git checkout -q --detach origin/lead; git ls-tree -l origin/lead $D/ | cut -c50-
