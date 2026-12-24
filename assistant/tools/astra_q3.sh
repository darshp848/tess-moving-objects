#!/bin/bash
# Ask Astra to try to break two results. Read-only, text in, text out.
S="."; cd "$S/tess-lead-view" || exit 1; mkdir -p "$S/astra3"
{
  cat <<'EOF'
You are an outside reviewer for a search for faint moving objects in TESS images. Everything you need is below; do not run anything heavy and do not change files. Try to break two results.

A. "Peak 3": claimed real trans-Neptunian object. Below are the record and an independent review.
B. "Sector 2 signal": claimed comet-like object. Below is the worker's page.

Answer in under 700 words, plain English, in this order:
1. For A: the strongest remaining way it could be wrong, and the single cheapest test that would show it. If you think it is sound, say so.
2. For A: what must be corrected or added before measurements could be reported to the Minor Planet Center, including how archive-image measurements are reported and which mistakes are common (times, station codes, uncertainties, links between nights).
3. For B: the most likely explanations in order, each with the test that separates it from the others. Say what you make of the 11 arcsec offset and of the shape in the ZTF stack.
4. For B: where else to look for the same object (which archives, which dates), most useful first.
5. Anything in the method that would make both results look better than they are.
Say clearly what you are unsure of. Do not invent sources.

===== A, record =====
EOF
  git show origin/lead:results/followup/peak3.md
  echo; echo "===== A, independent review ====="; git show origin/lead:results/followup/peak3_review.md
  echo; echo "===== B, worker's page ====="; git show origin/survey-b:results/part-b/s0002_1_3_peak_x1545.md
} > "$S/astra3/prompt.md"
wc -c "$S/astra3/prompt.md"; cd "$S/astra3" || exit 1
timeout 1500 codex exec --skip-git-repo-check -s read-only -m gpt-6.3-astra -c model_reasoning_effort=high -o answer.md - < prompt.md > log.txt 2>&1; echo "exit $?"; wc -c answer.md
