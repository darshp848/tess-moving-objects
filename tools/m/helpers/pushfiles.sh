#!/bin/bash
# pushfiles.sh "message" FILE...   commit only these files on survey-m and push; same lock as the driver
set -e; cd /home/user/tess-moving-objects; m="$1"; shift
exec 9>/tmp/git-m.lock; flock 9
[ "$(git branch --show-current)" = survey-m ] || { echo "wrong branch"; exit 1; }
git add -- "$@"; git commit -q -m "$m" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01T1ZLNA1k7EyTidkdhV6FYg" -- "$@"; git push -q origin survey-m; git log -1 --format='%h %cI %s'
