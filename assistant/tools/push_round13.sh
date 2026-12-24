#!/bin/bash
# Draft 3, the 2025 prediction and Astra's advice to the cloud branches. No personal details. Never forces.
S="."; T="Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"; F=results/followup; D=$F/peak3_mpc_draft
cd "$S" && python -I make_report.py | tail -1 || exit 1
cp signal3_mpc_draft.psv draft3.psv; sed "s#S = r'C:.*scratchpad'#S = '.'#" exact_place.py > exact_place_repo.py
if grep -q -i "[private words]" draft3.psv make_report.py exact_place_repo.py peak3_prediction_2025.md note-lead-r13.md note-review-r13.md note-methods-r13.md; then echo "PERSONAL DETAIL FOUND, not pushed"; exit 1; fi
cd "$S/tess-lead-view" || exit 1
push() { # branch, message; the function add_files does the work
  for try in 1 2 3; do
    git fetch -q origin; git checkout -q --detach "origin/$1" || return; "$3"; git commit -q -m "$2" -m "$T"
    git push -q origin "HEAD:refs/heads/$1" 2>/dev/null && { git log -1 --format="$1 %h %s"; return; }; echo "$1: try $try rejected"
  done; }
lead_files() { cat "$S/note-lead-r13.md" >> ADVICE.md; git rm -q --ignore-unmatch $D/draft2.psv; mkdir -p $D $F/code; cp "$S/draft3.psv" "$S/make_report.py" $D/; cp "$S/peak3_prediction_2025.md" $F/; cp "$S/exact_place_repo.py" $F/code/exact_place.py; git add ADVICE.md $F; }
review_files() { cat "$S/note-review-r13.md" >> NOTE-FOR-FABLE.md; git add NOTE-FOR-FABLE.md; }
methods_files() { cat "$S/note-methods-r13.md" >> NOTE-FOR-METHODS.md; git add NOTE-FOR-METHODS.md; }
push lead "Peak 3: prediction for a DECam image of June 2025 before any pixel; draft 3; Astra's advice" lead_files
push fable-review "Astra's advice for the review" review_files
push methods "One untried technique from Astra" methods_files
git checkout -q --detach origin/lead; cd "$S" && python -I make_report.py "[submitter]" | sed -n '1,24p'
