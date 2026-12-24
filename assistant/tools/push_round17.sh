#!/bin/bash
# Notes to lead and archive-hunt, new make_report.py and own fit to lead. No personal details. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; F=results/followup
cd "$S" && python -I make_report.py | tail -1; cp signal3_mpc_draft.psv draft4.psv; sed "s#S = r'C:.*scratchpad'#S = '.'#" own_fit.py > own_fit_repo.py
grep -q -i "[private words]" draft4.psv make_report.py own_fit_repo.py note-lead-r17.md note-archive-r17.md && { echo "PERSONAL DETAIL"; exit 1; }
cd "$S/tess-lead-view" || exit 1
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/lead || break
  cat "$S/note-lead-r17.md" >> ADVICE.md; git rm -q --ignore-unmatch $F/peak3_mpc_draft/draft3.psv; cp "$S/draft4.psv" "$S/make_report.py" $F/peak3_mpc_draft/; cp "$S/own_fit_repo.py" $F/code/own_fit.py; git add ADVICE.md $F
  git commit -q -m "Peak 3: own fit of the final positions, draft 4, what is left" -m "$T"; git push -q origin HEAD:refs/heads/lead 2>/dev/null && { git log -1 --format='lead %h %s'; break; }; echo "lead: try $try rejected"
done
bash "$S/push_note.sh" archive-hunt NOTE-FOR-A.md note-archive-r17.md "Peak 3 first: two Subaru sets"
cd "$S" && python -I make_report.py "[submitter]" | tail -1; date -u +%T
