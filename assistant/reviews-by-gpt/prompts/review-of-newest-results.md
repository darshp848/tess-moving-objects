You are an independent reviewer from another company's model. Read only: do not write or change files, do not push, no web use needed. Light computing only (one process, under a minute).

The folder you are in is a git repository of a blind search for slow objects beyond Jupiter in TESS images, plus follow-up in ground archives. Several AI sessions push to their own branches. Read them with `git log origin/<branch> --since="2026-12-24 12:30 +0000"` and `git show`. Wording rules: a "peak" is one TESS sector; a "linked candidate" is two sectors or a sector plus the ground; "confirmed from the ground" needs at least two nights that pass a rule written BEFORE looking.

Review only what was pushed since 12:30 UTC today on: origin/lead, origin/archive-hunt, origin/fable-followup-2, origin/fable-review, origin/linker, origin/known-desk, origin/survey-b, origin/survey-c, origin/survey-e, origin/survey-m, origin/survey-n, origin/gaia, origin/gaia-b. Do NOT review origin/fable-s11 and do not repeat your earlier reviews of S11 1-4, S13 1-3, S2 1-3 and the report text of signal 3 (ADVICE.md on origin/lead lists what was said).

For each branch look for, in this order:
1. A rule and its result pushed in the same commit, or a rule changed after the result was seen. Prove it with `git log -S`.
2. Many tries counted as one: how many sets, widths, nights or filters were tried, and what the honest chance of at least one pass is.
3. Numbers in a summary that differ from the result file. Recompute at least two per branch where the inputs are in the repository.
4. A known object or a published candidate that was missed (compare with the lists under known/ and on origin/known-desk, in the same frame and date).
5. Words stronger than the evidence.

Output: a table with branch, commit, file, what is wrong, how sure you are (certain / likely / possible), and the smallest fix. Then the three findings that matter most. Then a list of what you checked and found correct. Say plainly what you did not get to. Under 1000 words.
