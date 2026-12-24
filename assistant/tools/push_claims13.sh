#!/bin/bash
# Claims 53 to 56 to main. Never forces.
S="."; cd "$S/tess-moving-objects" || exit 1
git pull -q --ff-only origin main || exit 1
grep -q "^| 53 |" CLAIMS.md || cat "$S/claims-r13.md" >> CLAIMS.md
git add CLAIMS.md; git commit -q -m "Claims 53 to 56: orbit check, 2025 image, MPC format" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; git push -q origin main
git fetch -q origin; git log -1 --format='%h %s' origin/main; tail -5 CLAIMS.md | cut -c1-90
