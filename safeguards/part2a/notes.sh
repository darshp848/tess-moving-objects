cd "$(dirname "$0")"; PY=/tmp/claude-0/-home-user-tess-moving-objects/e10fe077-4a75-5228-b0cb-12b4d2989204/scratchpad/venv/bin/python
(cat head.md; $PY table.py; echo; cat tail.md) > NOTES.md
