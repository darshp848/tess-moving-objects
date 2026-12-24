# Review R: S3 1-3 slow peak (373.7, 1776.3) = 2026 XB1 = GCT0204, "confirmed from the ground"

Reviewer subagent of session R, 24 December 2026, 13:11 to 13:35 UTC (machine clock). Private. Nothing was sent or submitted to anyone.
All code here is my own; nothing of worker C's or agent F's code was imported. Their code was read only to find the viewer addresses and the meaning of their numbers.

## Verdict
- **Identity: same object.** The DECam positions of 2015 to 2018, the two TESS tracks, G. Cerati's DECam positions of 2023-24 (labelled 2026 XB1 in his file) and the 13 MPC positions of 2026 XB1 of December 2026 all lie on one orbit. The published orbit of 2026 XB1 itself cannot show this (2 to 5 day arc); the link is through the observations.
- **"Confirmed from the ground": holds.** I re-measured one image on each of the five nights (2015, two in 2017, two in 2018). All five pass my rule, written before I read a pixel. The exposure mid-times are right to 1 s.
- **Wording: correct.** Both records say "already known" and name G. Cerati (GCT0204) and 2026 XB1. Neither says "new".
- I found no mistake that changes the claim. I found five smaller mistakes or weak points, listed below.

## Test 1. Identity
**Sources, all read 24 December 2026, about 13:12 UTC.**
| Source | Orbit of 2026 XB1 | Arc, observations |
|---|---|---|
| JPL SBDB and Horizons (`sbdb.api`, `horizons.api`), orbit E2026X72 | a 28.49, e 0.101, i 17.88, node 88.98, U 9 | 2 days (1 to 3 Dec 2026), 8 observations |
| MPC `get-orb` | a 27.85, e 0.099, i 18.06, node 88.29, U 9, "poor" | 5 days, 13 observations; 1-sigma error of a: 262 au |
| MPC `get-obs` | 13 positions, 1 to 7 Dec 2026, sites 587 (11) and Z10 (2) | |
| SkyDex repository (public GitHub, commit ac8eb90), `gct-archive-407-tnos/catalog.csv` | GCT0204: a 39.43, e 0.3081, i 15.629, node 99.834, peri 340.111, column `mpc_designation` = 2026 XB1. No mean anomaly or epoch, so no place can be computed from this row | 2023-08-25 to 2024-11-20, 15 nights, 19 observations |
| same folder, `mpc_all_20261210_wave2_part5_part1_catalog_objects.psv` | 14 DECam positions (W84) labelled 2026 XB1, 2023-08-25 to 2024-11-20 | |

**What the published orbit can say (A).** Horizons, 2026 XB1, seen from TESS (`500@-95`), line fitted over each sector:
Sector 3: 2.78 deg from the track; Sector 30: 2.40 deg. Seen from W84 it is 2.7 to 2.9 deg from every DECam position. This is neither for nor against. An orbit from 2 to 5 days in 2026 has an error of hundreds of au in a; it says nothing about 2015 or 2018. So the test was turned round.

**Own orbit from the old data, run forward (B).** `orbit.py`, `t1_identity.py`: my least-squares fit to the 7 DECam positions of 2015 to 2018 only (worker C's measured values, error 0.1"), six free numbers. The motion is computed by JPL Horizons (osculating elements given to Horizons, which integrates with all planets), so the dynamics are independent of C's and F's integrators. Errors come from the fit covariance (linear).
- Fit: chi2 2.4 for 14 numbers. a 39.2865 +- 0.0037 au, e 0.30585, i 15.6343, node 99.654, peri 341.219. (C: 39.287 +- 0.003. F: 39.2876 +- 0.0079.)
- Check of the method: C's final state vector, turned into elements by my code and run through Horizons, gives C's DECam positions back to 0.17" or better.

| Predicted from DECam 2015-2018 only | Observed minus predicted | Predicted 1 sigma | Worst chi2 (2 numbers) |
|---|---|---|---|
| Cerati, 14 DECam positions 2023-24 | at most 1.5" | 2.4" to 3.3" x 0.2" | 1.2 |
| MPC, 11 positions site 587, Dec 2026 | at most 2.5" | 5.3" x 0.4" | 1.9 |
| MPC, 2 positions site Z10, Dec 2026 | at most 2.2" | 5.3" x 0.4" | 1.2 |
| TESS Sector 3 track (line centre; rate) | 1.7" (0.08 px); 0.65"/day (0.03 px/day) | track error 4", 0.5"/day | each number within 1.3 sigma |
| TESS Sector 30 track | 4.7" (0.23 px); 0.84"/day (0.04 px/day) | track error 5", 0.8"/day | each within 0.9 sigma |

Tolerance stated before the comparison: 2 sigma of the combined error for sky positions; for TESS 1 px (21") and 0.3 px/day. All are met with room.
- Without the 18 Sep 2017 position (which failed C's rule): the same, MPC within 2.4", predicted 5.4" x 0.4".
- With 2017 and 2018 only (no 2015): MPC within 11.9", predicted 37.6" x 0.7", worst chi2 1.7. So the identity does not hang on any one night.
- C's claim "predicts the MPC positions to about 3", predicted error 3.7" x 1.8"" (ground.md line 7): my numbers are 2.5" and 5.3" x 0.4". The same in substance.

**Pixel-to-sky step.** `t1_wcs.py`: SPOC WCS with distortion terms from the header of one frame per sector, read with an HTTP Range request from `stpubdata` (`tess2018277052940-s0003-1-3-0123-s_ffic.fits`, `tess2020280150913-s0030-1-3-0195-s_ffic.fits`); full-frame column = x + 44, row = y, 0-based.
- Sector 3: pixel (373.7, 1776.3) is RA 25.58651, Dec -6.40217. My orbit seen from TESS at that frame's time (JD 2458395.7401 TDB at the spacecraft, BARYCORR 0.0056 d taken off) is 1.4" from it (0.07 px).
- Sector 30: pixel (48.2, 1740.5) is RA 29.81619, Dec -4.42792; 7.9" (0.40 px) from the orbit at the frame time, which is 0.084 day before C's mid-time; the motion in that time is 0.40 px. So it agrees.
- **Says plainly: same object.**

## Test 2. DECam positions against the orbit, and the times
- Against the published 2026 orbit from W84: 2.66 to 2.91 deg off on every night (`t2_decam.json`). Not a test, for the reason above.
- Leave one night out, my fit, the other nights predict the night left out (`t2_decam.py`):

| Night left out | Observed minus predicted (E, N) | Predicted 1 sigma | chi2 (2 numbers) |
|---|---|---|---|
| 2015-12-27 z | -0.95", -0.46" | 2.73" x 0.18" | 0.37 |
| 2017-09-18 r | -0.03", -0.02" | 0.16" x 0.04" | 0.05 |
| 2017-10-30 i, z | -0.02", 0.07"; 0.07", 0.09" | 0.14" x 0.05" | 0.46, 0.49 |
| 2018-10-19 z | 0.11", -0.15" | 0.15" x 0.06" | 1.85 |
| 2018-11-30 r, g | -0.06", 0.04"; -0.08", 0.05" | 0.16" x 0.09" | 0.26, 0.37 |

 C wrote "every night predicted within 0.9"". Mine: within 1.05". Agrees.
- **Times.** Header MJD-OBS + EXPTIME/2 of the CCD images I downloaded, against C's mid-times: 2015-12-27 -0.6 s, 2017-09-18 -0.8 s, 2017-10-30 i -0.1 s, 2018-10-19 -0.3 s, 2018-11-30 r -0.9 s. For 2017-10-30 z and 2018-11-30 g I compared with the start times in the viewer list: 0.1 s and 0.9 s. All are exposure middles. (The DES convention adds 0.53 s; that is 0.0005" here.)
- File names: for the 2017 and 2018 images the time in the file name equals DATE-OBS to the second (for example `c4d_171030_045329`, DATE-OBS 04:53:29.19). For `c4d_151227_023318` DATE-OBS is 02:29:58.0, 200 s before the name. C's code (`vw.py`, function `mj`) takes file-name time + 45 s as the middle. That was wrong only for the 2015 image, by 170 s, and C corrected it (rules file, entry 12:43:57). At the object's rate that was 0.2" or less.

## Test 3. Pixels
Rule: `rules.txt`, first entry 13:18:16 UTC, written before any DECam pixel was downloaded; two amendments, each before the pixels they apply to (star box made larger; choice of other-night images from the lists). Code `t3_pixels.py`, numbers `t3_pixels.json`, picture `t3_cutouts.png`. Images: Legacy Surveys viewer, layer ls-dr10, whole CCD image and mask.

| Image | S/N at C's place | My centre minus C's | Width / stars | Other night, same place: S/N found (S/N expected if fixed) | Result |
|---|---|---|---|---|---|
| c4d_151227_023318 z | 13.4 | 0.05" | 0.95 (38 stars) | 2.4 (12.4), z, 2 Sep 2018 | PASS |
| c4d_170918_084653 r | 25.3 | 0.01" | 0.92 (20) | 0.6 (30.5), r, 18 Nov 2017 | PASS |
| c4d_171030_045329 i | 21.3 | 0.02" | 1.07 (15) | 1.7 (22.5), z, 27 Dec 2015 (no other i image listed; second try, the first had 2 common stars) | PASS |
| c4d_181019_042521 z | 8.6 | 0.01" | 0.70 (22), at the lower limit of the rule | 1.1 (8.4), z, 23 Nov 2017 | PASS, narrowly on width |
| c4d_181130_040106 r | 31.0 | 0.02" | 0.81 (52) | 0.9 (19.9), r, 18 Sep 2017 | PASS |

- C's S/N values were 13.2, 25.6, 21.3, 8.0, 27.8. Mine agree.
- 18 Sep 2017 failed C's own rule because of a cosmic ray in `c4d_151116_031324`. In that image (decam-493530-S2) I find masked pixels within 1" of the place and S/N -0.7 within 0.3" of it. That fits C's explanation. Under my rule, with another image, the night passes.
- The DR10 catalog source that made F's item e fail on 30 Oct 2017: I read the row from NOIRLab Data Lab (brick 0227m075, objid 3805): type PSF, nobs_i 1, i-band S/N 22, z S/N 2.1 from 5 exposures, anymask_z 2048, r and g S/N below 1. F's account is right: the catalog entry is the moving object in its single i exposure. In the 2015 z image at that place I find S/N 1.7 where a fixed source would give 22.5.

## Test 4. Rule before result, rule changes, wording
- **Worker C, commit times.** The rules file first appears in commit 67991af (12:12:20). That commit already holds rule 1, result 1, rule 2, result 2 and the joint orbit. Rule 4 and result 4a appear together in 4dfbc89 (12:20:51). Rule 6 and result 6 appear together in ffce0be (12:49:19). Only **rule 5** (30 Oct 2017) was pushed (12:20:51) before its result (written 12:25:32, pushed 12:49:19). So for the nights of 2018 and 2015 "rules written before looking" rests on the times C typed into the file, not on the commit history. The time on rule 1 (11:45:22) is, to the second, the time of commit 4380359, which does not hold the file. I have no sign that the order was other than stated; it cannot be shown from git.
- **Agent F, commit times.** Rules F-1 pushed 12:39:37 (87a2e46); result 12:51:32 (f72c9f2). C's results for 30 Oct 2017 and 27 Dec 2015 were pushed only at 12:49:19 and F's rules say F had seen C's files up to 12:20. So F's test of 2015 and of 30 Oct 2017 was written and pushed before either result was public. This is the clean pre-committed test, and 27 Dec 2015 passes it in full.
- **F's rule change** ("rule change for the catalog item", f72c9f2; rules_F lines 105-108). Before: e) no DR10 catalog source within 1.0". After the fail on 30 Oct 2017: e') a catalog source rejects only if the catalog has S/N >= 5 in a band with an exposure of another night. It was made after seeing the result, and it weakens item e. It is said openly and both counts are given (strict: one night; changed: two nights). The reason is sound and I confirmed it from the catalog row and from pixels (above). F's verdict rule is also met without the change: one night passing plus ZTF test B2.
- **C's rule change.** Rule 5 adds c' (other nights within 1 px instead of 2 px) after the 18 Sep 2017 fail. Both forms are reported and all later passes meet the first form. The 30 Oct 2017 region (0.41" x 0.19") came from an orbit that used the failed 18 Sep position as a trial. This is said in the record. My leave-one-out and pixel tests show the 18 Sep source is the object.
- **Wording.** survey-c `s0003_374_1776_ground.md` line 5: "already known: 2026 XB1, also listed as GCT0204 by G. Cerati (SkyDex). It is not our find." fable-followup rules_F line 139: "already known (G. Cerati, GCT0204 = 2026 XB1)". Clear. "Confirmed from the ground" is used as the project defines it (two or more nights on one orbit).

## Mistakes and weak points, with file and line
1. **survey-c `results/followup/s0003_374_1776.md` line 27** ("RA, Dec at mid-time 25.5771, -6.3989 (JD 2458395.72)"; the same numbers in `s0003_374_1776_tracks.json` lines 9-10 and 24-25). This is the centre of a straight line fitted to a curved path, not the object's place at that time. The object was 36" (1.7 px) from it, at 25.5865, -6.4022 (SPOC WCS, and the orbit agrees to 1.4"). Sector 30: also 36". Inside the linker it does no harm, because the model is fitted as a line too (my line fit of the orbit agrees to 1.7" and 4.7"). But the label is wrong, and anyone who uses these numbers as a position, for example in a known-object check by place with a small radius, is off by 1.7 px.
2. **survey-c `s0003_374_1776_ground.md` line 7** ("pass rules written before looking"): true by the file's own time stamps, but for rules 1, 2, 4 and 6 the rule and its result were committed together (67991af, 4dfbc89, ffce0be). Evidence rule 2 of CLAUDE.md asks for the commit first. Only rule 5 meets it.
3. **fable-followup `s0003_1_3_374_1776_rules_F.txt` line 127** ("its MPC/JPL orbit is from a 2-day arc (a 28.5, U 9)"): that is JPL's (8 observations, 2 days). The MPC's own orbit today uses 13 observations over 5 days and gives a 27.85. C's line 10 quotes the MPC one correctly. Small.
4. **survey-e `results/followup/s0007_336_1813.md` line 53**: the literal text `CONTROL_PLACEHOLDER` stands where a section should be.
5. **fable-followup `results/followup/s0007_1_3_921_1774.md` line 1** ("already known, 2026 ES136"): too firm for the evidence. See below: "probably" fits. Lines 9 and 16: F's refit puts the MPC-only orbit 72" (3.5 px) from the peak and could not say why worker D had 8.4 to 8.8 px. My fit (JPL dynamics, site X05, not the geocentre) gives 181" (8.8 px), as D had. Both lie inside the long error ellipse, so the verdict does not turn on it.

## Extra: identities claimed for Sector 7 (`t5_s7.py`, `t5_s7.json`)
Same method: my fit to the MPC positions alone (site X05), run back to Sector 7 seen from TESS; then one orbit through the MPC positions and the TESS peak place (error 30"); then the peak moved by 21 arcmin as a control. JPL, read 24 Dec 2026: 2026 ES136 orbit E2026-OA6, 39 days, 14 observations, U 9; 2026 EH139 orbit E2026U78, 97 days, 34 observations, U 6. The time that belongs to the peak pixel is taken as JD 2458503.75 +- 0.2 day (no frames on day 020; this adds up to 0.7 px along the track).

| | 2026 ES136, peak (921.4, 1774.2) | 2026 EH139, peak (1910.4, 1125.2) |
|---|---|---|
| Peak minus MPC-only orbit | 181" (8.8 px) | 271" (12.9 px) |
| Predicted 1 sigma (linear) | 2236" x 97" | 432" x 6" |
| chi2 (2 numbers) | 0.01 | 0.39 |
| Joint fit: MPC rms before, after; TESS residual | 0.039", 0.039"; 0.6" | 0.111", 0.112"; 1.3" |
| Control, 21' north: MPC rms; TESS residual | 0.47"; 126" (fails) | 0.23"; 1183" (fails) |
| Control, 21' east: MPC rms; TESS residual | 0.069"; 13" (**does not fail**) | 0.15"; 243" (fails) |
| Orbit speed at TESS | 3.58 px/day (F gives 3.62 for the peak) | 6.17 px/day (peak speed not compared) |

- **2026 EH139: same object, well supported.** The peak lies inside a thin region (95% area about 0.02 square degrees with the TESS error). F's "very probably" is fair.
- **2026 ES136: probably the same; cannot be made firm from a 39-day arc.** The 95% region is about 0.3 square degrees, and a place 21' east also fits. Speed, direction and brightness agree (F's numbers; I checked only the speed). The title should say "probably".
- **S7 1-4 = MIT TNO-8: not tested.** The paper prints a, e, i, q and r only, no place, node or perihelion angle, and the object is not in JPL. An identity test by ephemeris is not possible. E's "very probably" rests on four elements; I did not check the ZTF stack.

## Not checked
- F's ZTF stacks (S/N 27.9 and 27.8) and their controls. Not re-run.
- The g image of 30 Nov 2018 and the z image of 30 Oct 2017: pixels not re-measured (times checked from the list only).
- My positions use the same CCD WCS that the viewer serves; they are not an independent tie to Gaia. The agreement of 0.05" with C shows the same pixels were measured, not that the astrometry is right to 0.05". Cerati's positions (tied to Gaia DR3) fit the same orbit to 0.4", which bounds any common error.
- Magnitudes and depths: not re-derived. C's depth rule (and the 19 Oct 2018 image being 0.26 mag short of it) was not re-checked.
- C's control counts at 50 shifted places and the chance figure of 0.04 for the Sector 30 link: not re-run. The TESS detections themselves were not re-made; only the pixel-to-sky step and the tracks were tested.
- Whether GCT0204 and 2026 XB1 were linked by the MPC itself. The MPC list holds only the 13 positions of December 2026; Cerati's 2023-24 positions are not in it today. The equality comes from Cerati's own catalog column and from my orbit test.
- Whether anyone else has measured the DECam images of 2015 to 2018. SkyBoT, sb_ident and the MPC isolated-tracklet file: not queried.
- Error ellipses are linear. For the short-arc orbits of Sector 7 this is a guide only.
- The network: `api.github.com` refused this session for the SkyDex repository; I read it through the session's git proxy for public repositories (shallow, sparse clone at `/home/user/macrogrants/skydex`) and the public raw file address. No block was worked around.

## Files
`rules.txt` (rule and results with times), `hz.py` (Horizons helper), `orbit.py` (elements, fit), `data.py` (positions and where they come from), `t1_wcs.py/.json`, `t1_identity.py/.json`, `t2_decam.py/.json`, `t3_pixels.py/.json`, `t3_fig.py`, `t3_cutouts.png`, `t5_s7.py/.json`. Downloads are in `/home/user/work-r/s3/` (not in the repository). Requests: at most 4 at a time per host, client name `research-client/1.0`.
