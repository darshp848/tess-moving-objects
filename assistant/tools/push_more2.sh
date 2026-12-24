#!/bin/bash
# Task file for three normal cloud sessions to main, note to lead. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
grep -q -i "[private words]" "$S/tess-moving-objects/tasks/more2.md" && { echo "PERSONAL DETAIL"; exit 1; }
cd "$S/tess-moving-objects" || exit 1
git pull -q --ff-only origin main; git add tasks/more2.md; git commit -q -m "Task for three more sessions: two survey workers from the middle, single nights for stacked objects" -m "$T"; git push -q origin main; git fetch -q origin; git log -1 --format='main %h %s' origin/main
printf '\n## Three more sessions, about 12:50 UTC (`tasks/more2.md` on `main`)\nM and N (`survey-m`, `survey-n`) start in the middle of the free fields of parts B and C. A (`archive-hunt`) looks for single nights that show peak 4 and the S17 object alone, and for more nights of peak 3 outside DECam and CFHT. Workers B to E: from now on read the claims of all survey branches before you take a field.\n' > "$S/note-lead-r15.md"
bash "$S/push_note.sh" lead ADVICE.md note-lead-r15.md "Three more sessions: M, N and A"; date -u +%T
