#!/bin/bash
# what changed on the shared branches since the last look
cd /home/user/tess-moving-objects; git fetch -q; S=/home/user/mlog/.heads; touch $S
for b in main lead checker fable-review linker; do h=$(git rev-parse origin/$b 2>/dev/null) || continue; o=$(grep "^$b " $S | cut -d' ' -f2); [ "$h" = "$o" ] && continue
 echo "== $b"; if [ -n "$o" ]; then git log --format='%h %s' $o..$h | head -12; git diff $o $h -- READY.md PROTOCOL.md ADVICE.md CORRECTIONS.md ALERT-FABLE.md NEXT-FIELDS.md tasks | grep '^+' | cut -c1-700 | head -60; fi
 sed -i "/^$b /d" $S; echo "$b $h" >> $S; done
