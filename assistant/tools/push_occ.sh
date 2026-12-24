#!/bin/bash
# Corrected claims to main; the extra test to gaia-c. Never forces. Then print the lead's new gate results.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
cd "$S/tess-moving-objects" || exit 1
git add CLAIMS.md; git commit -q -m "Claims: occultation hardware corrected after a Fable review" -m "$T"; git push -q origin main; git log -1 --format='main %h %s' origin/main
cd "$S/tess-lead-view" || exit 1
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/gaia-c || break
  cp "$S/note-gaia-c.md" NOTE-FOR-C-occultations.md; git add NOTE-FOR-C-occultations.md; git commit -q -m "Extra test, lowest priority: can the log sharpen occultation predictions" -m "$T"
  git push -q origin HEAD:refs/heads/gaia-c 2>/dev/null && { git log -1 --format='gaia-c %h %s'; break; }
  echo "gaia-c: try $try rejected"
done
git fetch -q origin; git checkout -q --detach origin/lead
echo "== lead"; sed -n '1,22p' STATUS.md | cut -c1-700
echo "== newest result files"; git log -6 --name-only --format='-- %h %s' -- results | cut -c1-160 | head -30
