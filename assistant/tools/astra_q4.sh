#!/bin/bash
# Two questions for Astra, one after the other. Text in, text out, read-only. No name or address of the owner in either.
S="."; cd "$S/tess-moving-objects" || exit 1; mkdir -p "$S/astra4"
ask() { cd "$S/astra4" || return 1; timeout 1500 codex exec --skip-git-repo-check -s read-only -m gpt-6.3-astra -c model_reasoning_effort=high -o "$1.md" - < "$1-prompt.md" > "$1-log.txt" 2>&1; echo "$1 exit $? $(wc -c < "$1.md") bytes"; cd "$S/tess-moving-objects" || return 1; }
{
  cat <<'EOF'
You are an outside reviewer. Below are the draft data file and the draft message with which an amateur wants to report one trans-Neptunian object, measured in public DECam archive images, to the Minor Planet Center (MPC). Do not change files and do not run anything heavy. You may read the MPC's public documentation pages.

Answer in under 600 words, plain English:
1. Every line or column in the data file that the MPC's current rules would reject or question (ADES version, header names, trkSub, obsTime digits, rms fields, astCat, band, exp, notes, remarks, single positions in a night). Say what it should be and where the rule stands.
2. The message: anything wrong, overstated, missing or needlessly long. Is it right to submit the data first and then write to the Helpdesk with the submission id, for an unverified submitter?
3. The one thing most likely to get this declined, and what could be done about it with public images only.
4. What must be true of the positions before they count as final.
Say what you are unsure of. Do not invent sources.

===== data file =====
EOF
  cat "$S/draft2.psv"; echo; echo "===== message ====="; sed -e 's/^[submitter]$/[NAME]/' -e '/@/d' "$S/signal3_helpdesk_message.txt"
} > "$S/astra4/report-prompt.md"
{
  cat <<'EOF'
You advise a search for distant solar-system objects in TESS images. It has about seven hours left on several cloud machines (4 cores each). Do not change files and do not run anything heavy. Below: status, follow-up rules, pooled candidate table, methods tested so far, and the record of the second confirmed object.

Answer in under 800 words, plain English, most valuable first:
1. Where are the next real objects most likely to come from in the time left? Compare: more new fields; second sectors for the peaks at S/N 7.5 to 10; linking weaker peaks (6 to 7.5) between sectors; ground stacks (ZTF) straight from one-sector peaks; summing two sectors along one orbit before searching. Give a rough yield for each and say how you got it.
2. In several southern fields the forward search gives many more peaks than the reversed one in the slow range (17 against 2 in one group). List what could cause that apart from real distant objects, and the cheapest test for each cause.
3. The record of peak 4: the strongest way it could still be wrong, and the test for it.
4. One technique nobody here has tried that could find objects others have missed, with the reason and how to test it on known objects within two hours.
Say what you are unsure of. Do not invent sources.
EOF
  for x in lead:STATUS.md lead:FOLLOWUP.md lead:results/CANDIDATES.csv lead:results/followup/peak4.md; do echo; echo "===== $x ====="; git show "origin/$x"; done
  echo; echo "===== methods:METHODS.md (first part) ====="; git show origin/methods:METHODS.md | head -130 | cut -c1-900
} > "$S/astra4/next-prompt.md"
if grep -q -i "[private words]" "$S/astra4/report-prompt.md" "$S/astra4/next-prompt.md"; then echo "PERSONAL DETAIL in a prompt, stopped"; grep -n -i "[private words]" "$S"/astra4/*-prompt.md | cut -c1-160; exit 1; fi
wc -c "$S"/astra4/*-prompt.md; ask report; ask next
