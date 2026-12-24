#!/bin/bash
# Claims 57 to 60 to main. Never forces.
S="."; cd "$S/tess-moving-objects" || exit 1
git pull -q --ff-only origin main || exit 1
grep -q "^| 57 |" CLAIMS.md || cat "$S/claims-r14.md" >> CLAIMS.md
git add CLAIMS.md; git commit -q -m "Claims 57 to 60: signal 4 reviewed, Sector 17, Sector 11, the 2025 chip" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; git push -q origin main
git fetch -q origin; git log -1 --format='%h %s' origin/main; date -u +%T
