## How it was done
- Pipeline commit `0af6b87`, as `READY.md` names it, in its own worktree. No threshold and nothing in `search/` was changed.
- Fields: the free ones of part B from the middle outwards. The order (`tools/m/order.json`) was written at 12:44 UTC, before any field was loaded. A free field of `FIELDS.csv` that the linking desk named in `NEXT-FIELDS.md` went first, also when it was in part C. Those fields were picked because a peak from another sector should show up there, so they are not a random sample.
- Known answer first: Sector 19 camera 1 CCD 2 gave the lead's result to the last digit in both speed ranges (12:55 UTC).
- For every unmatched peak of z 7.5 or more: the picture was looked at, comets within 2 degrees and bodies beyond 3.5 au within 12 arcmin were listed, and for fast peaks the reviewer's test for crossing asteroids was run.

## Problems
- S28 1-4 failed once, when JPL Horizons dropped a connection while I had a second query open. The second try went on from the saved steps. I sent no JPL query beside a running field after that.
- S27 1-4 fast (80, 1174): I first took the steady speed ratio to Saturn as proof of stray light. Control objects show the same steadiness, so it proves nothing. The note was corrected. What remains is a separate stack of the raw rows that shows a band along the columns. The cause is not known.
- The five `depth.sn` numbers in the result files are percentiles, not speed groups. My first status page had this wrong. The limits here use the medians by speed.
- At 14 px/day and more, crossing main-belt asteroids can lift forward peaks and not reversed ones (`ALERT-FABLE.md`). Reversed counts are then too kind. Peaks there with z below 8.5 are not called strong.

## What was not checked
- Completeness was not measured in these fields. The limits are scaled from one full blind test in Sector 22 camera 1 CCD 4.
- The full known-object check, with objects announced since November 2026, is left to session K (`KNOWN.csv` on `known-desk`). I used the pipeline's list and the nearest comets and distant bodies.
- No ground images were looked at. No peak was stacked with separate code, except S27 1-4 fast (80, 1174).
- Known objects on the CCD for less than 18 days are not in the "Known" column. Missed known objects were named in `STATUS-M.md`, but the reason for each miss was not studied.
- Linking to other sectors is left to session P. I only listed peaks inside boxes written beforehand.
- Peaks between z 6.5 and 7.5 were not looked at one by one.
- The rest of part B that is not in the table was not searched by me. `CLAIMS-*.csv` on the other branches say who did which field.
