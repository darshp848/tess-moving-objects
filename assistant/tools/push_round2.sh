#!/bin/bash
# Corrections to main; the linker warning to the Gaia lead. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
cd "$S/tess-moving-objects" || exit 1
git add CLAIMS.md; git commit -q -m "Claims: corrections after the checker's rounds 3 to 5" -m "$T"; git push -q origin main; git log -1 --format='main %h %s' origin/main
cd "$S/tess-lead-view" || exit 1
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/gaia || break
  cat "$S/note-gaia-linker.md" >> ADVICE-GAIA.md; git add ADVICE-GAIA.md; git commit -q -m "Advice: the linker loses known objects, fix before the survey" -m "$T"
  git push -q origin HEAD:refs/heads/gaia 2>/dev/null && { git log -1 --format='gaia %h %s'; break; }
  echo "gaia: try $try rejected"
done
git fetch -q origin; git checkout -q --detach origin/lead
echo "last alert commit time: $(git log -1 --format=%ct origin/checker -- ALERT.md)"
echo "== worker C, own commits"; git log -4 --format='%h %cI %an %s' origin/survey-c; git show origin/survey-c:STATUS-C.md 2>/dev/null | head -12 | cut -c1-400
git ls-tree --name-only origin/lead | grep -E "^(READY|REPORT)"
