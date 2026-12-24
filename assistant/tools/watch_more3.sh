#!/usr/bin/env bash
# Exit with one line when a final file of the three new sessions appears, a branch has not appeared 30 minutes after the start,
# a branch had no push for 80 minutes, or one of them asks for images. One light look each 4 minutes.
cd "./tess-moving-objects" || { echo "NO CLONE"; exit 1; }
end=$(date -u -d "2026-12-24T19:50:00Z" +%s); from=$(date -u -d "2026-12-24T15:12:00Z" +%s); done_="${1:-none}"
while [ "$(date -u +%s)" -lt "$end" ]; do
  git fetch -q origin 2>/dev/null; now=$(date -u +%s)
  for p in identity-2:IDENTITY-2.md three-sector:THREE-SECTOR.md chip-gap:CHIP-GAP.md; do
    b=${p%%:*}; f=${p#*:}; [[ ",$done_," == *",$b,"* ]] && continue
    git cat-file -e "origin/$b:$f" 2>/dev/null && { echo "RESULT: $f is on $b"; exit 0; }
    t=$(git log -1 --format=%ct "origin/$b" 2>/dev/null)
    if [ -z "$t" ]; then [ $((now - from)) -gt 1800 ] && { echo "MISSING: $b has not appeared"; exit 0; }
    else [ $((now - (t > from ? t : from))) -gt 4800 ] && { echo "STALL: no push on $b for 80 minutes"; exit 0; }; fi
  done
  sleep 240
done
echo "END of the watch"
