# Sky that we have not searched yet

Written 25 December 2026, 00:10 UTC. Work on branch `survey-p`, made from `origin/lead`; push there only. **You send nothing to anyone.**

## Why
Of the 130 fields searched so far, the 78 that showed us sky for the first time gave 14 unlisted objects that were also seen from the ground. The 52 that showed the same sky again gave one (count by an AI adviser from `results/OBJECTS.md` and `results/checks/fields_done.json`; check it). So new sky counts, not more fields. In Sectors 42 to 46 TESS looked along the ecliptic, the plane of the planets, with all four cameras. We searched almost nothing there.

## The work
1. **The same search, unchanged.** Set up as in `READY.md` (branch `lead`) and run the check on Sector 19 camera 1 chip 2 first. Do not change a threshold, a cut or the code in `search/`.
2. **Choose fields by a rule written down first** (`survey-p/FIELD-RULE.md`, pushed before the first field): under 30% of the area already searched, within 30 degrees of the ecliptic, not a crowded star field, good depth. Start with Sectors 42 to 46; `python -m search.fields 42 46` makes the table. Say what you expect to find per field.
3. **Test on one field before the rest.** With planted and with known objects: half of them found at V 21.6 or fainter in the slow range, and at most 3 false signals of 7.5 or more on reversed and on shuffled tracks. Sector 46 camera 1 chip 4 looked noise-like in an earlier look, so do not use it as the test. If the field fails, try one more of another sector. If that fails too, stop, write down why, and take unsearched fields of other sectors by the same rule instead.
4. **Then field after field.** Claim each in `survey-p/CLAIMS.csv` before you start it; another machine may join you. Forward and reversed counts side by side, all peaks of 7.5 or more with place, motion and S/N. Prepare the next field while one runs: earlier sessions lost a quarter of their time between fields.
5. **Follow up while the machine works.** First the known objects: near the ecliptic most peaks will be faint main-belt asteroids, or objects that Rubin and others have reported since November 2026. Carry our motion to THEIR dates too (`IDENTITY-2.md`, branch `identity-2`). For what is left at z 8 or more: a second sector if there is one, then single images from the ground within about 60 days of the sector (`tasks/open.md`, step 4 and 5, gives the rule for "seen again").
6. A reviewer on the Fable model tries to break every signal that you want to call seen again.

## Output on `survey-p`
Push after every field. `survey-p/RESULT.md`: fields done, area of new sky, counts forward and reversed, depth, table of unexplained peaks and what was done with each, what was not checked. Names A33 and so on are given by session `open-1`; call yours P1, P2 and so on.
Start no new field after **05:15 UTC**, everything by **06:30 UTC on 25 December 2026**.

No astronomer has checked this work; say so. Plain words. One sector is never a discovery. Never "new" or "first". No personal data, no local paths. Contact nobody, publish nothing.
