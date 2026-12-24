# Survey report, worker D

24 December 2026, state at @@TIME UTC. Blind search of TESS camera 1 fields with the lead's pipeline (commit `35ee0c5` for S13 1-4, `0af6b87` for the rest; nothing in `search/` changed). All vetting, follow-up and review was done by AI sessions. No astronomer has checked anything. This worker sent nothing to anyone.

## Result in short
- @@NF survey fields and two second-epoch fields (S46 1-4; S46 3-2, slow range only, for the linking desk: no match for its pair).
- **Three objects without a match in the lists checked are seen on the ground:** S32 1-2 (Centaur-type, a 17.6, i 46.7, 19.9 au; TESS S32 and S5, archive DECam images of four nights, ZTF), S6 1-4 (Centaur-type, 13.9 au; another survey has measured it too, tracklet C1M76NP) and S7 1-3 (trans-Neptunian, 38.8 au). Each passed an independent AI review, with corrections that are in the records. "Seen on the ground" means archive images; nobody has pointed a telescope at them.
- **One linked candidate:** S11 1-2 fast (Centaur-type if real, 6.5 au): one sector and one DECam night, no second night, no review.
- **Five peaks turned out to be objects reported by others that the MPC file of 23 December lacks or misplaces:** DP2-U001 (which also fits MIT Candidate-6), GCT0130, NSC0474 = GCT0229, 2026 GW20, and very probably TESS TNO-1.
- Two clean peaks failed in second sectors that held 95 to 100% of their orbits (S38 1-3, S11 1-2 slow). A clean picture in one sector is not enough.

## What was searched
Fields done: the table below. Part B was shared with workers B and M; at 17:08 UTC no field of part A, B or C was free. S28 1-4 was left to M.
Speed 6 to 18 px/day (fast) and 1 to 6 px/day (slow). Check field S19 1-2: identical to the lead's result. Each CCD covers 143 square degrees; several fields show the same sky two years apart, so the areas must not be added up as different sky.

@@FIELDS

@@TOTALS

Forward counts contain known objects; reversed ones do not. No field had more than 10 reversed peaks at z 7.5 (`noisy`). Injected test objects for every field are in the S/N columns. Full blind injection tests were not run by me; the lead's 50% limits are V 22.0 (fast) and 21.6 (slow).

**2026 GW20 counts as missed in S33 1-4 in the table above only because its catalog orbit is wrong. It was found in S33 1-3.** The catalog magnitude of comets is not reliable.

## Peaks with z >= 7.5 that match no catalog object within the tool's limits
"Reported" objects, residues and open peaks together. Positions at mid-sector. S46 1-4 is left out: it lies near quadrature and has 38 forward and no reversed fast peaks at 7.5, most of them probably faint asteroids near their stationary points. None of those was followed, except the S6 1-4 object, found there at the predicted place.

@@PEAKS

## Records
| Object or peak | File in `results/followup/` |
|---|---|
| S6 1-4 (959.9, 1071.9) | `s6_1_4_960_1072.md`, `_review.md` |
| S7 1-3 (1666.0, 1976.8) | `s7_1_3_1666_1977.md`, `_review.md` |
| S11 1-2, two peaks | `s11_1_2_two_peaks.md`, `s11_1_2_R.md`, `s11_1_2_T.md` |
| S33 1-3 (746.0, 485.9) = 2026 GW20 | `s33_1_3_746_486.md` |
| S6 1-3 (101.5, 665.3) = DP2-U001 | `s6_1_3_102_665_candidate6.md` |
| S1 1-4, two peaks | `s1_1_4_slow_two_peaks.md` |
| S38 1-3 and 1-4 | `s38_1_3_1650_1522.md`, `s38_1_4_1231_1320.md` |
| S32 1-2 (814.7, 1533.2) with S5 1-2 (758.9, 696.6) | `s32_1_2_815_1533.md`, `_review.md` |

Code, logs and rules of the helpers and reviewers: `results/followup/code_d/`. Known-object tools: `tools/d/`.

## Failed checks and problems
- S7 1-3 object: no peak in S61 1-4 at the place written before (z 7 to 8 expected). TESS shows it in one sector only.
- The known-object check at the TESS date misses short-arc objects: 2026 GW20 was 16 deg off. `tools/d/lastobs.py` closes this for objects with an orbit. One-sector peaks without an orbit stay exposed to it.
- In the slow range many poor or incomplete orbits pass near any track. WEAK and REPORTED mean something only with a small shift, or when the place along the orbit is published.
- The first DECam analysis of the S6 1-4 object said "nothing there" because a mask removed moving objects. Corrected and reviewed.
- An early bug in my orbit code made the first tests slow, not wrong. My loop lost some minutes at restarts. One field (S28 1-4) was started twice by two workers and stopped here.
- Several time stamps in notes were typed by hand and were a few minutes wrong. The commit times count.
- I downloaded two public CSV files of the SkyDex repository before adding it to the session in the proper way.
- Hosts: `astroarchive.noirlab.edu` resets connections, the Data Lab often answers 500, SkyBoT failed, `skydex.org` shows a browser check (not tried further).

- For the S32 object the DECam rule and its result came in one commit, so the order cannot be proven for three of its four nights.

## Not checked
- Peaks between z 6.5 and 7.5 (saved for the linking desk). Peaks marked "at the threshold" got only a look at the picture or none.
- Moving electronic ghosts of bright bodies, except for the S11 1-2 fast peak.
- Objects at less than about 4.5 au, faster than 18 px/day, or on the CCD for less than half of the sector.
- Fields of part B not done by B, D or M by the end: see the claims files.
