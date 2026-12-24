# Review of peak 2 (S19 1-2, x 848, y 803)

24 December 2026, 14:40 to 16:30 UTC. Own code only (`orb.py`: n-body, DE440s, light time, topocentric). TESS tracks not checked.

## Verdict: real. Not known to the MPC by designation. Others reported it before us.

## 1. Orbit against the tracklets (measured)
- The claimed ZTF state, propagated by me, misses the seven observations by -0.50" to -0.82" east and +0.18" to +0.35" north. G37 rate: -6.54, -0.21 "/h observed, -6.55, -0.22 predicted.
- The raw Isolated Tracklet File holds both tracklets. My scan (2009 on) finds nothing else within 300". Chance within 3": 0.0003.
- Seven observations alone: one orbit fits (chi2 1.8, 8 dof) but 15 to 25 au all fit. At the claimed distance they give i 31.43, node 300.26. Compatible; weak alone.

## 2. ZTF pixels the claim did not use
Rule 14:59, image list 15:16, then pixels (`rules.txt`). Difference images, at most 4 per night and filter, 244 shifted places.

| Set | images, nights | S/N at the predicted place | highest control | r, g |
|---|---|---|---|---|
| N1: 2018 to 2024, not used by the claim | 272, 169 | 17.7 | 3.0 | 22.53, 23.02 |
| N2: after 2024 (to 25 October 2026) | 109, 67 | 16.5 | 3.1 | 22.20, 22.79 |

Both pass (5.0 or more, above every control).
- **Failure:** run 1 gave 0.16 and 0.99. About 5% of cutouts had a broken noise estimate and took all the weight. I added a cut on image depth alone. The table is run 2 (run 1: `ztf_result_test_run1.json`).
- In 2025-26 the source sits 0.1" from the tracklet-bent orbit, not at the claimed orbit 0.6" away. So ZTF ties the tracklets to this object.
- My r for 2018 to 2024 is 0.44 mag fainter than the claimed 22.09. Not explained.
- An orbit from my 17 ZTF normal points alone predicts the tracklets within 0.23".

## 3. Single deep images: CFHT MegaPrime, September 2009 (new)
From CADC metadata, 2001 to 2026 (the claim searched 200 days around TESS). Rule 15:19, place fixed 16:07, then pixels. Astrometry: Gaia DR3, 54 to 82 stars, rms 0.06" to 0.08".

| Night (UTC) | exposures | S/N each | offset from prediction | same sky place on the other night |
|---|---|---|---|---|
| 2009-09-20 | 2 x 450 s g | 18 (mean of 2, differenced) | +1.8", +0.8" | absent |
| 2009-09-21 | 3 x 450 s g, 2 x 450 s i | 33 to 36 (g), 28 to 30 (i) | +1.7" to +1.9", +0.7" to +0.8" | S/N 0.1 to 1.4 |

- Rule met. Same offset on both nights within 0.1"; g 23.6 to 23.7 (23.7 expected), i 22.6 to 22.8.
- **The night of 2009-09-21 shows the object alone**: five single exposures, a moving point source. On 2009-09-20 a g 22.9 star lies 1.5" away, so that night needs the other as a template.
- The offset is 2.0 formal sigma along the track. The claimed orbit misses by 0.6".
- Not finished: 2008-10-27 (3 x 450 s i). My star match failed on that chip (4 to 9 stars), so the null there (S/N -2.0, 1.2, -0.3) is **no test**. 2008-10-25 g: about 14" off the detector by header WCS.
- Too shallow: Suprime-Cam 2005, CaHK 2024, PS1 warps (not fetched). DECam, Legacy Surveys: no exposure at its place and date.

## Refined orbit (measured)
7 CFHT + 17 ZTF normal points + 7 tracklet observations, 2009 to 2026: chi2 35.0, 56 dof. Heliocentric, J2000 ecliptic, epoch JD(TDB) 2458828.506383:

a 27.5630 +- 0.0008, e 0.35682 +- 0.00001, i 31.51204 +- 0.00001, node 300.15277 +- 0.00003, peri 189.9719 +- 0.0022, M 329.6629 +- 0.0022, q 17.7280 +- 0.0002. State vector: `final_orbit2.json`.

Place for 2026-12-25 08:00 UTC, Palomar: RA 107.66207, Dec +32.51882, moving -6.66, -0.04 "/h, 17.37 au.

**Errors:** formal 0.10" for that place; realistic 0.3". My one tested formal error (2009) was off by 2 sigma, and ZTF points are stack centroids with a 0.1" floor I chose. The claim's a +- 0.0013 holds: mine differs by 0.0005.

## 4. Is it known? (read, then computed)
- MPCORB of today, 1,603,515 orbits. By elements: none matches (nearest: 2025 MV401, a 32.9, e 0.10).
- By place: 236,894 orbits (a over 5 au, or arcs in days), each on its own last date. The only distant one within 1 degree is (523729) 2014 OX393, 7.4' away, 16.4 au, a different orbit. **Its last observation is dated 2025-12-21, the night of LA10352.**
- SkyDex repository (cloned 14:55): no tracklet name, no such orbit. Web: nothing.
- Not checked: SkyBoT, MPChecker, JPL identification, embargoed lists.

## 5. What the tracklets mean
- First recorded: CFHT 2009 (M31 survey, unreported). First reported: Lowell Discovery Telescope, 21 December 2025, probably by chance in a field aimed at 2014 OX393 (my inference). Then Bok, 17 January 2026.
- Two nights give no designation, so it sits unlinked. Anyone may link it. **Do not call it new or ours.** Say: "no designation found on 24 December 2026; reported by others".

## What could still make it false
- Nothing I can name: three ground telescopes, 17 years, one orbit.
- Open: the TESS tracks (not reviewed), the 0.44 mag difference, the 2008 chip, a designation issued after today's files.
