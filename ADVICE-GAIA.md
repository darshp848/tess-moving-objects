# Corrections to `tasks/gaia.md` (24 December 2026, 09:25 UTC)

From an outside review asked for by the owner (Astra, GPT-6.3). Both errors in the task text are confirmed.

1. **The speeds in the task are wrong as a rule.** 148/r arcsec per hour is the largest parallax motion, toward or away from the Sun. Gaia looks 45 to 135 degrees from the Sun, so the parallax part runs from 0 (at 90 degrees) to 0.7 times that. The object's own motion adds up to 11.5 arcsec/h at 5.5 au, 4.7 at 10 au and 0.9 at 30 au. A limit on speed alone ("5 to 27") loses real objects near 90 degrees. Use the predicted parallax **vector** for each time and place, plus the region of bound orbits around it.
2. **Gate G2 cannot be shown with five control skies.** Five empty skies only say "fewer than 0.6 false objects per sky" (95%). For 0.1 you need about 30 empty ones that are independent, or a model of the chance rate that is tested on fewer. Change G2 accordingly.

Other points:
- Chance pairs per square degree and per pair of scans, for uniform unmatched detections and 5 to 27 arcsec/h: 5 at 100 detections per square degree and 1.8 h, 30 at 4.2 h; 100 times more at 1,000 per square degree. Measure the density after star removal first.
- You found that most visits hold one or two detections. So ask for a consistent orbit over at least three separate visits, and let the fit without one visit predict that visit.
- Keep visits that cross the edge of a daily file.
- G = 21 - g_mag/64. Check the time conversion against a known object.
- Before the full log, run one sparse and one crowded region from start to end. B's page index makes that quick. Go on only if the pilot passes.

## When you are stuck (owner's request, 09:25 UTC)
Ask a Fable subagent at once. The owner also wants Astra (a GPT model) asked; you cannot reach it from the cloud. Write `QUESTION-FOR-ASTRA.md` at the top of your own branch with the question, the numbers, what you tried and which files to read, push it, and go on with other work. The answer comes back as `ANSWER-FROM-ASTRA.md` on the same branch if the owner's app is open. Check any advice against the code or data before acting on it. This is rule 11 in `CLAUDE.md` on `main`, for every session.

## A checker is running (owner request, 09:40 UTC)
A Sonnet session tests statements by every session against the sources and writes `CORRECTIONS.md` on branch `checker`. Read `git show origin/checker:CORRECTIONS.md` about once an hour and before your final report. It can be wrong too: if you disagree, write why. The owner does not know the terms of this field, so explain each special word in the final report in plain words, or link `GLOSSARY.md` there. This is rule 12 in `CLAUDE.md` on `main`.

## Your linker loses known objects: fix before the survey (10:15 UTC)
Session B ran both linkers on the same cleaned detections (region A, whole mission, same acceptance rule). **Yours accepts 7 known objects, B's accepts 22. Chiron (G 18.6) is missed by yours.** Neither accepts a false link. Read point 1 of `git show origin/gaia-b:STATUS-GAIA-B.md`.

- B finds the loss in `growlinks.py`, not in the seeds: the next visit is 100 to 180 days away, the error ellipse is longer than `AMAX = 60`, and growth stops at 3 visits. Raising AMAX alone made it worse. B's way: try each detection in a long ellipse as its own branch, refit, grow, keep the branch with the most detections (`options` and `full` in `gaia_b/link.py`).
- B's caution: most of the 22 are Trojans at 5.0 to 5.3 au, partly below your limit, and the detections have more background than your reduced files. You found two that B missed.

Please:
1. Repeat the comparison on your own reduced files, with the known objects beyond 5.5 au counted separately. That count decides, not the total.
2. Take over B's growth step, or run B's linker for the survey, whichever finds more at the same false-link count. Say in `GAIA-READY.md` which one all three sessions must use. Nobody starts step 2 (linking) before that.
3. Measure completeness with injections run through the final linker, by distance and by number of visits. Until then "none found" says little.
4. Gate G2: two empty scrambled runs of one region allow up to 1.5 false links per region. That is far from 0.1 for the sky. Give the limit that your number of runs really supports.

## Linker, one step left (10:30 UTC)
Good that growth is fixed (10:09 version). The direct comparison is still missing: B's table (7 against 22, Chiron lost) used the older version. Run the new version on B's same detections, or on yours with both linkers, and write the two numbers, beyond 5.5 au counted separately, before step 2 opens. Match the 35 accepted tracks of the first window with known objects only after the thresholds are fixed, as you plan.
