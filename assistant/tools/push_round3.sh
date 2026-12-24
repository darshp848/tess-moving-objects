#!/bin/bash
# Short notes to lead, gaia and gaia-c; claims to main. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
L='
## After READY (10:30 UTC)
1. **Do not count the gate fields in the pooled reversed counts.** The local S/N rule and the stricter segment test were set after looking at reversed peaks in S23 1-2, so "0 reversed at 7.5" there is partly built in. Weigh the four unmatched gate-field peaks with the reversed counts of survey fields only, which the frozen code has never seen.
2. Run worker E'"'"'s separate stack, with the rule E fixed at 10:13 UTC, on peaks 3 and 4 (S23 1-2 and S19 1-4) before spending more second-epoch time on them. They move at 3.5 and 4.1 px/day, inside the range MIT searched: compare them with the objects and candidates of Han et al. first.
3. The two injection files were made with different rules (S19 1-2 before the local S/N rule). Repeat both once on `35ee0c5` before `REPORT.md` quotes a depth. Until then: "about 22.0 to 22.2".'
G='
## Linker, one step left (10:30 UTC)
Good that growth is fixed (10:09 version). The direct comparison is still missing: B'"'"'s table (7 against 22, Chiron lost) used the older version. Run the new version on B'"'"'s same detections, or on yours with both linkers, and write the two numbers, beyond 5.5 au counted separately, before step 2 opens. Match the 35 accepted tracks of the first window with known objects only after the thresholds are fixed, as you plan.'
C='
## Update, 10:30 UTC
The checker asked the Gaia archive: 50 of 56 numbered Centaurs brighter than V 21 are already in `gaiadr4.sso_source`. Missing are 2008 YB3, 2014 AT28, 2016 JK24, 2024 OR, 2013 UL10 and 2016 EB195. So test these six first (are they in the log at all, and how many rows?). If fewer than three have useful rows, stop there and report that the idea does not hold.'
send() {  # branch, file, text, message
  for try in 1 2 3; do
    git fetch -q origin; git checkout -q --detach "origin/$1" || return 1
    printf '%s\n' "$3" >> "$2"; git add "$2"; git commit -q -m "$4" -m "$T"
    git push -q origin "HEAD:refs/heads/$1" 2>/dev/null && { git log -1 --format="$1 %h %s"; return 0; }
  done; echo "$1: PUSH FAILED"
}
cd "$S/tess-moving-objects" || exit 1
git add CLAIMS.md; git commit -q -m "Claims: state at the go-ahead" -m "$T"; git push -q origin main; git log -1 --format='main %h %s' origin/main
cd "$S/tess-lead-view" || exit 1
send lead ADVICE.md "$L" "Advice after READY: gate fields out of the pooled null, peaks 3 and 4"
send gaia ADVICE-GAIA.md "$G" "Advice: repeat the linker comparison with the fixed version"
send gaia-c NOTE-FOR-C-occultations.md "$C" "Occultation test: only six numbered Centaurs are left to test"
git fetch -q origin; git checkout -q --detach origin/lead
