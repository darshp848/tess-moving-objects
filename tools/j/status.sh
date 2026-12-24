#!/bin/bash
# writes STATUS-J.md from tools/j/notes.md and the result files, and pushes it
cd /home/user/tess-moving-objects
{ echo "# STATUS, survey worker J"; echo "Updated $(date -u +%H:%M) UTC, 24 Dec 2026."; echo; cat tools/j/notes.md; echo; cat tools/j/open.md; echo; /home/user/venv/bin/python tools/j/table.py; } > STATUS-J.md
( flock 9; git add STATUS-J.md tools/j; git commit -qm "STATUS-J: ${1:-update}

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01T1ZLNC2MPBQUf4G5ygXxkw"; git push -q origin survey-j ) 9>/home/user/git.lock; git log --oneline -1; git status -sb | head -3
