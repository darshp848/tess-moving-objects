#!/bin/bash
# Task file for five more sessions to main, note to lead. Prints fresh ids and the time. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
grep -q -i "[private words]" "$S/tess-moving-objects/tasks/more.md" "$S/note-lead-r14.md" && { echo "PERSONAL DETAIL"; exit 1; }
cd "$S/tess-moving-objects" || exit 1
git add tasks/more.md; git commit -q -m "Task for five more sessions: part A, second follow-up, known-object desk, linking desk" -m "$T"; git push -q origin main; git fetch -q origin; git log -1 --format='main %h %s' origin/main
cd "$S/tess-lead-view" || exit 1
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/lead || break; cat "$S/note-lead-r14.md" >> ADVICE.md; git add ADVICE.md
  git commit -q -m "Five more sessions join" -m "$T"; git push -q origin HEAD:refs/heads/lead 2>/dev/null && { git log -1 --format='lead %h %s'; break; }; echo "lead: try $try rejected"
done
python -c "import uuid; [print(uuid.uuid4()) for _ in range(5)]"; date -u +%Y-%m-%dT%H:%M:%SZ
