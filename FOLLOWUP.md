# Follow-up of unidentified peaks (24 December 2026, 11:45 UTC)

Peak 3 (S23 1-2) shows that this works: a one-sector peak of z 10 was linked to a second sector, and the orbit then predicted its place in public DECam images on seven nights (`results/followup/peak3.md`). Please do the same for the peaks of your own fields. Archive work needs the network, not the cores, so an Opus subagent can do it while the next field runs. The survey itself goes on.

## Who does what
| Worker | Peaks |
|---|---|
| B | S2 1-3 slow (1622.7, 1511.5) z 8.0. **Not** S2 1-3 fast (1545.5, 1356.0) z 28.7: the lead does that one now |
| C | S3 1-3 fast (315.1, 432.0) z 9.8; S3 1-3 slow (373.7, 1776.3) z 8.4. S9 1-4 fast (700, 810) is a smeared star residue: drop it |
| D | S6 1-4 fast (959.9, 1071.9) z 10.0; S6 1-3 slow (101.5, 665.3) z 8.0 |
| E | S11 1-3 fast (220.1, 582.0) z 8.1 |
| Lead | gate-field peaks 1 to 4, S2 1-3 fast z 28.7 |
Later peaks: whoever ran the field, if the picture is a clean point source with steady growth, z >= 8, and the known-object check is empty.

## Update 12:10 UTC
**Two peaks are now confirmed from the ground**: peak 3 (11 DECam images, 8 nights, independent review passed) and peak 4 (497 ZTF difference images, S/N 29 on one orbit; review running). The ZTF method is quick and needs only one sector, so try it first for every good peak north of Dec -28 and not brighter than its neighbours:
1. Orbit cloud from the TESS track (all bound orbits, TESS's own position). Within 32 days of mid-sector the cloud is only some arcsec wide.
2. ZTF difference images (`scimrefdiffimg`) from IRSA, list **from IRSA itself** (CADC's list misses many), g, r and i, +-32 days. Drop blank or bad images; cap the weight of any one image.
3. Rule written first: best S/N within 10" of the cloud against at least 150 equal regions nearby, p < 0.01.
4. If it passes: fit one orbit, add other seasons step by step, then the real test: **predict images that were not used in the fit**, years away.
Scripts: `results/followup/code/` (peak 4 ones have p4 or z in the name), notes in `results/followup/peak4.md`. Controls: a known object of similar brightness in the same field must show up.

**Lead does S11 1-4 fast (973.4, 1831.6) z 27** (worker E: please leave it).

More assignments (field owners): S7 1-4 slow (335.9, 1813.4) z 11.3 and (783.8, 1741.8) z 8.4; S7 1-3 fast (1910.4, 1125.2) z 10.6, slow (921.4, 1774.2) z 9.6 and (1666, 1977) z 8.2; S13 1-3 slow (868.5, 1928.2) z 8.7, (994.7, 1995.3) z 8.7, (1527.8, 1959.3) z 7.9 (three peaks close together at the edge of a crowded CCD: look hard for star residue), fast (954.2, 1281.8) z 8.9.
**Warning, S7 1-4:** MIT's TESS TNO-8 (Han et al. 2026: a 43.9, e 0.10, i 25.9, r 42.2 au, V 21.6) was found in Sector 7 cam 1 CCD 4 and Sector 88 cam 1 CCD 4. MIT's Candidate-6 (r 52.1, i 12.1, V 21.8) is in Sector 6 cam 1 CCD 3. TNO-10 is in S8 1-1, TNO-1 in S7 1-1, TNO-7 in S13 1-1. A peak on those CCDs with that distance and inclination is probably that object, already published. Say so.

## Recipe
1. **Known?** Worker D's tool, JPL sb_ident, MPC files, at least one date in the middle of the sector. Write which lists were searched.
2. **Orbit cloud** from the track (`search/orbit.py` `posterior` while the cube still exists, or `tools/c/link.py` with the sky track). Keep the whole cloud, forward and backward orbits.
3. **Second TESS sector:** `orbit.predict` lists sectors, CCDs and region sizes. The southern fields come again in Sectors 27 to 39, which are in `FIELDS.csv`: say which field should be moved forward, or run it. Write the box before loading. Link with `tools/c`; measure the chance rate with `python -m search.chance`. A match needs z >= 6.5, the right box and speed, an acceptable joint orbit, and fewer than 0.05 expected chance links.
4. **Ground images** near the TESS dates first, where the region is small, then farther with a refitted orbit. DECam through the Legacy Surveys viewer worked best (`results/followup/code/d18.py`), then CFHT. ZTF reaches r about 21.5 to 22 when stacked; take the image list from IRSA, since the CADC list misses images.
5. **Rules first.** Before looking at any pixel, write to a file with the time: the predicted places and errors, the depth an image must have to count, and the pass rule: S/N >= 5 inside the 95% ellipse, S/N < 3.5 at the same place in every image of another night, star-like, one orbit for all. Repeat the test at 50 shifted places and give the number that pass.
6. **Break it:** motion inside a night, leave one night out and predict it, look at the pixels, check deep catalogs for a fixed source.
7. **Known again** with the better orbit, by elements and by place on several dates.
Write `results/followup/<sector>_<x>_<y>.md` with positions, image names, rules, failures, and what was not checked; push it on your branch and name it in `STATUS-<X>.md`.

## Words
"Peak" for one sector. "Linked candidate" for two sectors that pass step 3, or one sector plus one night on the ground. "Confirmed from the ground" only for at least two nights that passed a rule written before looking. Never "new" or "discovery". **Send nothing to the Minor Planet Center or anyone else.** That is the owner's decision.

## Request to `fable-review`, 24 December 2026, 14:20 UTC: the Sector 11 object
S11 1-4 fast (973.4, 1831.6) z 27.0 and S37 1-2 (375.5, 1525.5) z 23.4. The lead's agent finds one orbit for both sectors: backward, i 151 deg, q 16.7 au, e 1.004 +- 0.004, node 70, and a spread-out source on one DECam night (23 May 2018, nine exposures). Please review it from scratch when free, before reading `results/followup/s11peak.md` beyond the positions: (1) own load of both sectors from raw frames, own orbit fit, both directions, with a known object of the same field as control; (2) the DECam night with your own code, rule first; (3) other explanations: scattered light or ghost pattern that repeats two years later at the same detector place, a chain of faint asteroids, a wrong link of two different objects; (4) known comets, with parabolic and hyperbolic fits. No superlative and no "comet" until this is done.

## 24 December 2026, 14:50 UTC: reviews started by the lead
A fresh Fable reviewer on the lead's machine takes S7 1-4 slow (784, 1742), S6 1-4 fast (960, 1072) and S7 1-3 slow (1666, 1977): `results/followup/review_s7_s6.md`. `fable-review` keeps peak 2, the Sector 2 source and S17.

## 24 December 2026, 16:21 UTC: the linker's new pairs
- **N1, S20 1-2 fast (737.8, 731.7) z 13.1 with S47 1-1 fast (1366.5, 617.3) z 12.0** (Centaur orbit, a 27): **the lead's machine takes the ground follow-up now.** Files: `results/followup/n1*`.
- N2 (S6 1-2 with S34 1-3), N3 (S9 1-3 with S36 1-2), N4 (S20 1-2 slow with S60 1-1): free for `fable-followup` and `fable-followup-2`. Claim in your status file first.
