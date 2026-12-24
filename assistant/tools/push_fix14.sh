#!/bin/bash
# S11 1-4 stays with the lead: correct the task file on main and the note on lead. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
cd "$S/tess-moving-objects" || exit 1
git add tasks/more.md; git commit -q -m "S11 1-4 stays with the lead; session G starts with S13 1-3" -m "$T"; git push -q origin main; git log -1 --format='main %h %s'
cd "$S/tess-lead-view" || exit 1
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/lead || break
  printf '\n**Correction, S11 1-4 fast z 27.0:** you took it at 12:33, so it stays with you. Session G starts with the three slow peaks of S13 1-3. A two-body check of JPL'"'"'s 4,099 comets and 11,699 orbits that reach 6 au finds nothing at RA 211.267 Dec -30.087, JD 2458610.34 with that motion: the nearest comet of similar speed is 6.5 deg away. 2013 AZ60 and 2012 GM12 come out where they should. Astra is looking at ordinary explanations for this one and the Sector 2 source; its answer follows here.\n' >> ADVICE.md
  git add ADVICE.md; git commit -q -m "S11 1-4 stays with the lead; no known comet or far orbit there" -m "$T"; git push -q origin HEAD:refs/heads/lead 2>/dev/null && { git log -1 --format='lead %h %s'; break; }; echo "lead: try $try rejected"
done
