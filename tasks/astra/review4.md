You are an independent, strict reviewer. Work in a clone of this repository with all branches: `git show origin/<branch>:<file>`, `git log`, `git grep`. You may run your own code on the JSON files. Push nothing, contact nobody. Of `README.md` in this folder only the sections "Where things are" and "Words" apply to you; you hand over one text, not a zip.

Review the results of a TESS search for outer solar system objects that were pushed after 14:40 UTC on 24 December 2026:
1. **A11**: `origin/survey-e:results/followup/s0018_867_1974.md` with its rules and JSON files. It is called "confirmed from the ground" and nobody has reviewed it. Is the order of rules and results provable from git? Was the DECam rule borrowed from another object? Is the 2014 position the same object? Recompute what you can from the JSON.
2. **A4, A5, A6**: `origin/lead:results/followup/review_s7_s6.md` and `origin/survey-d:results/followup/s7_1_3_1666_1977_review.md`. Two reviews of A4 exist: where do they disagree?
3. **A8**: `origin/lead:results/followup/s2peak.md`. "Confirmed from the ground" by the main session, "linked candidate" by `origin/fable-review:REVIEW-FABLE.md`. Who is right by the words of `origin/lead:FOLLOWUP.md`?
4. **A9**: `origin/fable-s11:REVIEW-S11-FABLE.md` against `origin/lead:results/followup/s11peak.md`. Is "undecided" fair, or does the evidence say more?
5. **A13**: the newest commits of `origin/identity-2` (ZTF windows). Are the many windows and seasons counted in the chance number?
6. **The findings page** `origin/main:FINDINGS.md`: which line is now wrong, too strong or too weak?

For each: verdict in one line, the evidence (branch:file and the words or numbers there), what would change your mind, and the one check that would help most. Look hardest for: a test changed after a look, a chance number that ignores the number of tries, a position used both to fit and to confirm, two sessions sharing the same code or data and called independent, an identification missed.

At most 900 words. Do not praise. End with a list "Fix now", most important first.
