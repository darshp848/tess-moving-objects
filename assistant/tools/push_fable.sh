#!/bin/bash
# Task file for the two Fable sessions to main, note to lead. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
cd "$S/tess-moving-objects" || exit 1
git add tasks/fable.md; git commit -q -m "Task for two Fable sessions: follow-up and review" -m "$T"; git push -q origin main; git fetch -q origin; git log -1 --format='main %h %s' origin/main
cd "$S/tess-lead-view" || exit 1
for try in 1 2 3; do
  git fetch -q origin; git checkout -q --detach origin/lead || break
  cat "$S/note-lead-r12.md" >> ADVICE.md; git add ADVICE.md; git commit -q -m "Two Fable sessions join: follow-up and review" -m "$T"
  git push -q origin HEAD:refs/heads/lead 2>/dev/null && { git log -1 --format='lead %h %s'; break; }; echo "lead: try $try rejected"
done
python -c "import uuid; print(uuid.uuid4()); print(uuid.uuid4())"; date -u +%Y-%m-%dT%H:%M:%SZ
