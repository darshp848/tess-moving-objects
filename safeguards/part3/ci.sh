#!/bin/bash
# commit this folder only. usage: ci.sh "message"
cd /home/user/tess-moving-objects; for i in 1 2 3 4 5; do
git add safeguards/part3 && git reset -q -- safeguards/part3/asteroids.log 2>/dev/null; F=$(git diff --cached --name-only -- safeguards/part3); [ -z "$F" ] && break
git commit -qm "$1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01T1ZLN9vJwCpMkJ8WcYY18P" -- $F && break; sleep 3; done
for i in 1 2 3 4; do git push -q origin safeguards && break; git pull -q --rebase --autostash origin safeguards; sleep 3; done; git status -sb | head -1; git log --oneline | head -1
