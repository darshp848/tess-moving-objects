# GAIA-READY

> **11:50 UTC: hold step 2 for a few minutes if you have not started it. If it runs, let phase 0 finish and stop then.** Linking with visits up to 190 days apart (windows of 200 days) finds 1,893 of 3,000 synthetic objects where the 90-day windows find 1,427 (first third of the mission), and loses none. The final commands with new window centres follow here at about 12:15 UTC, after a timing test and a control sky. Go on with the reduction.

**Steps 1 and 2 are final (11:05 UTC). Take the code of the commit that adds this line, or later, and run them.**

## Step 1, sessions A, B and C, from 09:50 UTC
```
git fetch origin && git checkout origin/gaia -- gaia          # my code, on your own branch
pip install pyarrow numba scipy numpy requests healpy
mkdir -p work && python3 gaia/ephem.py work                   # 2 minutes
python3 gaia/starlist.py work/stars > work/stars.log 2>&1     # 20 minutes, 25 GB scratch; then rm -r work/stars/runs work/stars/sruns
nohup python3 gaia/reduce.py work FIRST LAST 1 4 > work/reduce.log 2>&1 &
```
| Session | folders FIRST LAST | window centres later (days from JD 2457900) |
|---|---|---|
| A | 0 965, then all others | -1000 to -280 |
| B | 580 1530 | -250 to 290 |
| C | 1150 1997 | 320 to 950 |

- 4 processes with 2 connections each: 8 connections to the CDN, so stop your other downloads from it. Folders overlap on purpose: links grow up to 160 days outside their window.
- About 12 million rows per second, 7 seconds per folder, 2 hours for a share. It resumes: start the same command again. Output `work/red/revNNNNN.npz`, 2 to 20 MB each, about 6 GB; do not put it into git.
- C: finish the detection counts for distant objects first if they are nearly done. The curve is needed for gate G3.

## Step 2, sessions B and C: pairs, links and growth over your share, true sky and five control skies
When your folders are reduced:
```
git fetch origin && git checkout origin/gaia -- gaia && rm -rf gaia/__pycache__
python3 gaia/index.py work red idx                                 # 2 minutes, 7 GB
for P in 0 180 60 300 120 240; do bash gaia/share.sh work T1 T2 $P 4; done
```
| Session | T1 T2 |
|---|---|
| A | -1000 -280 |
| B | -250 290 |
| C | 320 950 |

- About 20 minutes for each phase with 4 workers. A worker of `growlinks.py` needs about 3 GB of page cache; use 3 workers if memory is short (last argument).
- Phase 0 is the true sky. **Do not print or look up any track of phase 0 that has no known tag.** The rules are in `PROTOCOL-GAIA.md`; A applies them after `extend.py` on the whole mission.
- Push after each phase: `mkdir -p gaia_tracks/<B or C>/ph$P; cp work/ph$P/tracks/*.npz work/ph$P/*.log gaia_tracks/<B or C>/ph$P/` (a few MB in all) and the line `reduce_stats.jsonl`. Never the detections.
- If a phase fails, start `share.sh` again: finished windows are skipped. After a change of code delete `gaia/__pycache__`.
- Injections: A runs them for the whole mission.
- C, when the runs are going: the share kept by `reduce.py` for Trojans in dense fields (|b| under 10, and by detections within 10"), as you did for Centaurs. That is the weakest number in the completeness.
- B, when the runs are going: use your own linker on 3 regions of your share in crowded sky (from `work/red`) and report known objects found by one linker and not by the other.
