#!/bin/bash
# Two questions for Astra side by side. Text in, text out, read-only, no personal details. Uses the files on the branches.
S="."; cd "$S/tess-moving-objects" || exit 1; mkdir -p "$S/astra5"; show() { echo; echo "===== $1 ====="; git show "origin/$1" 2>/dev/null | cut -c1-1500 | head -"${2:-120}"; }
{
  cat <<'EOF'
You are an outside reviewer of a search for distant objects in TESS images. Do not change files or run anything heavy. Two very strong moving signals have no known match: Sector 2 camera 1 CCD 3 (z 28.7, V about 21, 344 arcsec/day) and Sector 11 camera 1 CCD 4 (z 27.0, V about 21, 13.2 pixels/day, about 275 arcsec/day, RA 211.267 Dec -30.087 at JD 2458610.34; its best distance is 15.7 au on a backward orbit). A separate check moved all 4,099 JPL comets and 11,699 orbits that reach 6 au to those dates: no match. Objects this bright that far away are usually known, so be suspicious.
Answer in under 600 words, plain English, most likely first:
1. What ordinary things could these be (each with the reason and the cheapest decisive test)? Think of asteroids near their turning points, objects with poor or lost orbits, reflections inside the camera, a slow satellite or spacecraft, a comet not in the list, and faults of the search itself.
2. For Sector 11: is a distance near 15.7 au on a backward orbit really forced by the numbers, or does a nearer forward orbit fit as well? Work it out roughly from the motion of the Earth near opposition.
3. Which public images would settle Sector 11 fastest (south of ZTF's reach for difference images)?
Say what you are unsure of. Do not invent sources.
EOF
  show survey-e:STATUS-E.md 26; show survey-b:results/part-b/s0002_1_3_peak_x1545.md 90; show fable-review:REVIEW-FABLE.md 40
} > "$S/astra5/bright-prompt.md"
{
  cat <<'EOF'
You are an outside reviewer of two claims about distant objects found in TESS images and then in stacked ground images. Do not change files or run anything heavy.
Claim 1: the object from Sector 17 camera 1 CCD 3 is real, about 23.5 au from the Sun. Claim 2: "peak 4" is real, about 35 au away.
Answer in under 600 words, plain English:
1. For each: does the evidence as written support "confirmed from the ground"? Name the weakest link and the strongest single number.
2. Look for circular steps: images used both to fit and to test, freedom in the orbit that lets the highest noise peak win, controls that had less freedom than the object, or a rule changed after a look.
3. One extra test for each that could still break it, using public data only.
4. Whether a report to the Minor Planet Center could ever be made from stacked images without single-image positions, and what would be needed.
Say what you are unsure of. Do not invent sources.
EOF
  show survey-b:results/followup/s0017_1_3_955_1606.md 140; show fable-followup:SUMMARY-FABLE.md 40; show lead:results/followup/peak4.md 150; show lead:results/followup/peak4_review.md 120
} > "$S/astra5/stack-prompt.md"
grep -q -i "[private words]" "$S"/astra5/*-prompt.md && { echo "PERSONAL DETAIL, stopped"; exit 1; }
wc -c "$S"/astra5/*-prompt.md | head -2; cd "$S/astra5" || exit 1
for q in bright stack; do ( timeout 1500 codex exec --skip-git-repo-check -s read-only -m gpt-6.3-astra -c model_reasoning_effort=high -o "$q.md" - < "$q-prompt.md" > "$q-log.txt" 2>&1; echo "$q exit $? $(wc -c < "$q.md") bytes" ) & done; wait
