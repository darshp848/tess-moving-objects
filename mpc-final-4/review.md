# Review of TMOA35.psv (sha256 7c60f8dc13c95d8b)

25 December 2026. Written by an AI program (Claude Fable 5.2) as an independent reviewer. No astronomer has checked this. Nothing was sent to anyone. I did not read the fit numbers of the session I review.

**Verdict: yes, I would report it, after the comment lines are corrected (see 5).**
**Main doubt:** the frame of 2016 belongs to a survey for distant objects (program 2016B-0288, PI Sheppard, from the header) that had this source at S/N 47 on several nights, so that team may hold it already, as an unlinked tracklet or under a name my checks could not test.

## 1. My own fit (own integrator, own light time, no shared code)
Sun (inner planets added to it), Jupiter to Neptune from DE440s, RK4 with 2-day steps, station places from the Center's list (W84, X11).
- 11 positions, 10 nights, 2016-09-01 to 2024-09-04. Chi-square 7.21, 16 degrees of freedom, chance 0.97. Rms 0.062 (RA), 0.041 (Dec) arcsec. Largest residual 1.45 sigma (2024-08-24, RA, -0.17 arcsec).
- Heliocentric ecliptic J2000, epoch JD 2459467.5 TDB: a 44.091 +- 0.003 au, e 0.37441 +- 0.00004, i 19.4035 deg, node 91.374, peri 248.620, M 358.412, q 27.5831 +- 0.0002 au.
- Distance from the Sun at the positions: 27.95 au (2016) to 27.58 au (2023), 1 sigma 0.0003 au. No orbit within 3 sigma is inside 5 au or unbound. It is near perihelion, inside the orbit of Neptune.

## 2. Leave-out and shift tests (real refits)
- Each night left out and predicted from the rest: offsets 0.04 to 0.23 arcsec, 0.4 to 1.7 sigma. Worst: 2024-08-24 (0.23 arcsec, 1.7 sigma). 2016 is predicted to 0.06 arcsec (1 sigma of the prediction 0.20).
- Groups (gap over 60 days): 2016, 2018, 2019, 2020, 2023 (4 nights), 2024 (2 nights). Each moved by 10 arcsec in 24 directions, then refitted. Least rise of chi-square: 2204 (group 2024). No group can be moved by 10 arcsec. Largest shift that stays within 3 sigma: 0.2 to 0.65 arcsec.
- Without 2016: least rise 1989, largest shift 0.7 arcsec. Without the VST night: least rise 465 (group 2016), 1.5 arcsec. Without 2024: least rise 436 (group 2023), 1.5 arcsec.
- My strict stop flag did not trip in the shifted refits (chi-square in the thousands). A linear solution agrees with the refits to about 10 percent, so the result holds.

## 3. File check
- All 11 lines: place equals the second program to all digits; error is the larger of the two; time, band, exposure and magnitude equal the first program's json.
- Headers read again by me (Legacy Surveys viewer, NOIRLab Data Lab for 2016, ESO header service for the VST): start + half the exposure equals the file time to 0.00 s in all 11. Filters and program numbers agree. Stations are right.
- No line twice, no future date. "10 nights", "9 of 10 nights have a single position", "One orbit fits all positions", "Times are mid-exposure": true.

## 4. Trying to break it
- Unrelated sources: each night is hit to 0.25 arcsec or better by the other nights, and magnitudes agree over the years (r 22.4 to 22.6, i 22.1 to 22.35 on both telescopes, z 22.1 to 22.2, g 23.0). A chain of chance sources would not do that on 10 nights. I did not measure pixels myself.
- Selection after the fact: real, and stated in the notes. Four of the six left-out positions lie 0.11 to 0.25 arcsec from my orbit of the file (under 2 sigma per axis); the two of 2013 and 2014 I did not test. The file's fit does not need any single night.
- Errors: chi-square is low (chance of a value this low about 0.03). The errors look about 1.5 times too large. That is the safe side.
- Weak points: both VST positions have S/N near 6; 2024-08-24 has S/N 7. The header time and both programs' times come from the same header words; earlier sessions checked clocks with known asteroids to about 10 s only.
- The code of the session: I found no bug that gives a false PASS. `shift10.py` takes the lowest chi-square of three starts and does not test that the refit converged; with rises in the thousands against a limit of 9 this cannot change the result. `check4.py` does not test the comment lines.
- Known objects, one test only: the JPL identification service lists no asteroid or distant object within 0.05 deg of the place of 2023-07-17 (control: 20 bodies within 0.5 deg, the nearest 287 arcsec away). The query for 2016 timed out.
- Not checked by me: the Center's own files, isolated tracklets, lists of the 2016 team, the pixels, the TESS track.

## 5. Wrong or doubtful in the file
1. "First seen in TESS images (Sector 69)": not shown and likely untrue. The 2016 images were taken by a team that searches for such objects. Write "Found by us from a signal in TESS images" or drop the line.
2. "these are archival images and cannot be repeated": misleading. The lists of an earlier session show two more 400 s frames of 1 September 2016 at the same pointing, and frames of 2 and 5 September. A third VST frame exists too. I would add the other two frames of 1 September 2016 if they pass the same rule; three positions at S/N near 47 make that night stand alone.
3. "measurements ... with AI tools (Claude and GPT)": the notes say both measuring programs are Claude and the GPT measurement is still to come. True only once it is done.
4. ADES: no format problem found. There is no `# observers` block; the public submit schema (IAU-ADES, read today) marks it as optional. No magnitude on the 2016 line (allowed). I did not run the official validator.
5. The file holds a person's name and an account name. The repository rule says no personal detail of the owner. The owner must decide this.
