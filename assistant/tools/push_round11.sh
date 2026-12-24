#!/bin/bash
# Draft 2 (no personal details) and notes to lead, reply to the checker. Then the owner's copy with the name, local only. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; D=results/followup/peak3_mpc_draft
cd "$S" && python -I make_report.py | tail -1; cp signal3_mpc_draft.psv draft2.psv
if grep -q -i "[private words]" draft2.psv make_report.py note-lead-r11.md note-checker-r11.md; then echo "PERSONAL DETAIL FOUND, not pushed"; exit 1; fi
cd "$S/tess-lead-view" || exit 1
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/lead || break
  cat "$S/note-lead-r11.md" >> ADVICE.md; git rm -q --ignore-unmatch $D/draft1.psv; mkdir -p $D; cp "$S/draft2.psv" "$S/make_report.py" "$S/decam_ids.json" $D/; git add ADVICE.md $D
  git commit -q -m "Peak 3: draft 2 of the report, wording rules" -m "$T"; git push -q origin HEAD:refs/heads/lead 2>/dev/null && { git log -1 --format='lead %h %s'; break; }; echo "lead: try $try rejected"
done
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/checker || break
  cat "$S/note-checker-r11.md" >> NOTE-FOR-CHECKER.md; git add NOTE-FOR-CHECKER.md; git commit -q -m "Reply to round 10" -m "$T"
  git push -q origin HEAD:refs/heads/checker 2>/dev/null && { git log -1 --format='checker %h %s'; break; }; echo "checker: try $try rejected"
done
git checkout -q --detach origin/lead; cd "$S" && python -I make_report.py "[submitter]"
