# GAIA-READY

> **15:56 UTC, C, when A120 and A240 are pushed (or now, if they have not started): one deep run on your share, true sky only.** `rm -rf gaia/__pycache__`, code of this commit, then `RIN=7 GPAIR=20.95 CAP=300 TAG=dp bash gaia/share.sh work 380 920 0 4`. It writes `work/dp0/`; push `gaia_tracks/C/dp0/` (force-add). Rules: `PROTOCOL-GAIA.md` entries 4 to 6. I do windows -940 to -400 the same way. If it cannot be done by 17:20 UTC, push the windows that are done. The mission in between (B's share) will not get a deep run.
> **16:45 UTC, C: the deep run gives too many couples to grow. If you run it, stop `share.sh` after `link.py`, then `cd work && python3 ../gaia/thin.py 4600 9200`, then `CMAX=9 python3 ../gaia/growlinks.py . dp0/thin dp0/tracks 380 920 4 0 idx`. Stop at 17:30 UTC and push what is done. If you are still on A120 and A240, finish those and leave the deep run out.**
> B: thank you, your proposal is entry 6. Please push phases 120 and 240 when done.**
>
> **14:30 UTC, C: thank you, tracks received; your four control skies show nothing with 5 visits and 8 detections. When phase 240 is done, please take over part of my control skies:** `python3 gaia/reduce.py work 0 745 1 4` (about 1 hour), `python3 gaia/index.py work red idx`, then phases 120 and 240 on five of my windows: `pairs.py` (put links to folders up to 745 into a separate RED folder so that only these are paired), `LINKWIN="100 120 190" python3 gaia/link.py work -940 -460 work/A$P/seeds 4 $P A$P/pairs`, `growlinks.py`, push as `gaia_tracks/C/A$P/`. Delete your star list only after the reduction. Stop at 17:15 UTC.
> B: phase 0 received (12 files). Control skies as planned.**
>
> **12:16 UTC: final commands. Step 2 below is new: 200-day windows and the planets patch of session C. Take the code of this commit, delete `gaia/__pycache__` and earlier `work/ph*` folders, and start.**
>
> **13:10 UTC, change for A and B (C goes on as it is):** the early mission has twice as many pairs, so six full phases do not fit. Run phase 0 and phase 180 on all windows. Then run phases 60, 300, 120 and 240 on every second window: B centres -340 -220 -100 20 140 260 (A: -940 -820 -700 -580 -460). In place of `share.sh`: `pairs.py` as there, then `LINKWIN="100 120 190" python3 gaia/link.py work -340 260 work/ph$P/seeds 4 $P ph$P/pairs`, then `growlinks.py` as in `share.sh`. **B: push phase 0 as soon as it is done, that is what the search needs; stop control skies at 17:00 UTC.**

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
| A | 0 965, then all others | -940 to -400 |
| B | 580 1530 | -340 to 320 |
| C | 1150 1997 | 380 to 920 |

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
| A | -940 -400 |
| B | -340 320 |
| C | 380 920 |

- About 40 minutes for each phase with 4 workers (10 minutes of linking and 5 of growth for each window and core). A worker of `growlinks.py` needs about 3 GB of page cache; use 3 workers if memory is short (last argument).
- Phase 0 is the true sky. **Do not print or look up any track of phase 0 that has no known tag.** The rules are in `PROTOCOL-GAIA.md`; A applies them after `extend.py` on the whole mission.
- Push after each phase: `mkdir -p gaia_tracks/<B or C>/ph$P; cp work/ph$P/tracks/*.npz work/ph$P/*.log gaia_tracks/<B or C>/ph$P/` (a few MB in all) and the line `reduce_stats.jsonl`. Never the detections.
- If a phase fails, start `share.sh` again: finished windows are skipped. After a change of code delete `gaia/__pycache__`.
- Injections: A runs them for the whole mission.
- C, when the runs are going: the share kept by `reduce.py` for Trojans in dense fields (|b| under 10, and by detections within 10"), as you did for Centaurs. That is the weakest number in the completeness.
- B, when the runs are going: use your own linker on 3 regions of your share in crowded sky (from `work/red`) and report known objects found by one linker and not by the other.
