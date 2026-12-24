#!/bin/bash
# SURVEY-J.md = hand-written text (tools/j/survey_*.md) + numbers from the result files
cd /home/user/tess-moving-objects
{ echo "# SURVEY, worker J (24 December 2026)"; echo; echo "Written $(date -u +%H:%M) UTC. Pipeline \`search/\` at commit \`0af6b87\`, unchanged."; echo; cat tools/j/survey_top.md; echo; echo "## Fields, counts, depth"; echo; /home/user/venv/bin/python tools/j/survey.py; echo; cat tools/j/survey_mid.md; echo; /home/user/venv/bin/python tools/j/table.py | sed -n '/no match in/,/matched to a known/p' | sed '$d'; echo; cat tools/j/survey_end.md; } > SURVEY-J.md
wc -w SURVEY-J.md
