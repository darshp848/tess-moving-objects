#!/bin/bash
# push.sh "message" path...   commits the paths and pushes branch survey-p. The lock keeps parallel jobs apart.
cd "$(dirname "$0")/.." || exit 1
m="$1"; shift
exec 9>/tmp/survey-p.lock; flock 9
[ "$(git rev-parse --abbrev-ref HEAD)" = survey-p ] || { echo "wrong branch"; exit 1; }
ls survey-p/known/s*.* >/dev/null 2>&1 && git add -f survey-p/known/s*.csv survey-p/known/s*.json
git add -- "$@"; git commit -q -m "$m

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01T1ZLNCCoBYgHJNkiYB3WJ1"
for i in 1 2 3 4; do git push -q origin HEAD:refs/heads/survey-p 2>&1 && { git log -1 --format='pushed %h %s'; exit 0; }; sleep $((4*i)); done
echo "PUSH FAILED"; exit 1
