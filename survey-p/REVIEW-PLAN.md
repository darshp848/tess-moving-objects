# Review of survey-p by a Fable subagent

25 December 2026, 02:00 UTC. AI reviewer; no astronomer has checked this. Nothing was sent to anyone. Read only; no search run, no image opened.

## 1. Is `runfield.py` the same search?
- `match` equals `search.known.match` line for line; `report.summary` uses the patch; threads are set before numpy. No other difference found.
- **Doubt, S42 1-2 fast.** The runner of commit 5c2b4bcf imported numpy before `search`, and the log shows the fast half was not run again ("already done"). Its counts and three unexplained peaks near z 8.0 may come from the four-thread run.

## 2. Test on S43 1-3: what RESULT.md must say
- Slow V50 21.65 against 21.6: passed by 0.05 mag, about its own error. Ceiling 0.76. Slower than 2.7 px/day: V50 21.28.
- Known objects: by the written rule (20 days on chip) only Chiron counts; C/2023 RS61 had 16 days. Both are 2 to 3 mag brighter than the limit: no test of depth. Slow objects at V 21.7: 2014 OB394 found, 2015 RR245 missed; at V 22.4 to 22.5: 0 of 2.
- Light limit 0.75: set after S42 1-2 failed, with the value of S43 1-3 known, committed 1.5 minutes before the first S43 1-3 counts.
- Sectors 82 and 83 had no planted-object test. Give each field's depth S/N.
- **Two checks disagree on S42 1-2:** planted V50 20.8 (2 of 33 at V 21.75 to 22), yet 4 of 4 known slow objects to V 21.92 found. Pipeline V is fainter than catalogue V for 11 of 12 known objects (median 0.45 mag). Name the scale of every number.

## 3. Known-object check
- `known/s0042_1_2.json` and `known/s0043_1_3.json` hold fast peaks only. Run the check after both ranges; the queue does not.
- CROSS is decided before the reverse test, so a CROSS peak is never compared with short-arc objects.
- "0.3 of the signal at those times" is what a steady object gives when crossings touch 3 of 8 segments. About 10 of 46 CROSS verdicts in the tuning fields have 30 to 40% with 2 to 4 crossings. Compare with the share of time.
- Tracklets end April 2022: none for Sectors 82 and 83.

## 4. Follow-up rules
- Copies are shifted inside one 800 arcsec box. For a 120 arcsec region about 5 to 10 are independent; 200 copies then cannot show 0.01. Require box area over region area of 100 or more, else "no result".
- Reference images may be 0.8 mag shallower; a still source of S/N 5 can stay under 3.5. Require the reference sum to reach the hit's flux at S/N 5.
- The test used JPL tracks, not TESS peaks. Check the 8 arcsec region with pipeline tracks of 2014 OB394 and 2014 MA70.

## 5. Plan to 05:15
- Loading fills all four cores. 410 min are queued, 240 are left.
- Sector 43 and 44 fields first: tested frame type, tracklets, and a neighbour sector for a second look.
- No light value yet: S83 1-3, S82 1-3, S44 1-2, S83 1-2, S82 1-1. The loader does not check.
- `runqueue.py main` starts loaded fields after 05:15. Cut `ORDER.csv` so the last search ends near 05:45.

## 6. Idea to test offline
Orbit-prior score: density of catalogued distant objects at the peak's (distance, motion) over density of sign-flipped reversed peaks there. Rank by z times this ratio. On the 167 finished fields, split by field: at today's reversed count, do more known objects pass?
