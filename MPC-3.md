# MPC-3: positions of A19, A27 and A32 for possible reports

Session `mpc-3`, 24 December 2026, 21:02 to 21:37 (JPL queries for A27 still running) UTC. Rules pushed 21:05 UTC, before the first measurement (`mpc/RULES.md`; one dated addition at 21:30). **Nothing was sent to anyone. No astronomer has checked any of this.** All work was done by AI sessions. "Not in the lists" means only: not found on 24 December 2026 in the lists named in each note.

| Object | Verdict | Positions, nights | Rms per axis (arcsec) | Largest difference between the two codes | Main doubts |
|---|---|---|---|---|---|
| **A19** (TMOA19) | **ready** | 8 on 6 nights, March 2018 to February 2020, DECam | 0.041 | 0.068 arcsec (1.5 sigma) | the size of the orbit (a 265 au) hangs on the two end nights; one telescope only; two exposures on a masked chip edge left out |
| **A27** (TMOA27) | **ready with a named doubt** | 18 on 10 nights, December 2015 to November 2020: 15 DECam, 3 CFHT | 0.029 | 0.025 arcsec (0.9 sigma) | CFHT: two header times differ by 3.3 s and no asteroid tested them; one image 25 px from a chip edge |
| **A32** (TMOA32) | **ready with named doubts** | 6 on 5 nights, January 2019 to March 2021, DECam | 0.036 | 0.009 arcsec (0.2 sigma) | few nights, weak orbit (13 arcsec error in 2025); one faint image (S/N 6.2); time of 2 March 2021 checked only to 10 s |

| Object | a (au) | e | i (deg) | q (au) | Epoch JD (TDB) |
|---|---|---|---|---|---|
| A19 | 265.07 +- 0.24 | 0.9242 | 108.226 | 20.09 | 2458530.5 |
| A27 | 66.207 +- 0.006 | 0.4687 | 22.679 | 35.18 | 2458395.5 |
| A32 | 53.70 +- 0.03 | 0.632 | 24.651 | 19.76 | 2458890.5 |

Heliocentric, ecliptic J2000, from the reported positions alone, without TESS; formal errors, too small. TESS agrees with all three.

## What the owner has to decide
1. **A32: wait, or send six positions.** Another session (GPT-6.3 Astra) measured eleven later images, 2021 to 2025. The NOIRLab archive resets connections from this machine and no other open route has them, so they were not measured here and are **not** in the draft. My recommendation: have a session that reaches the archive measure them by these rules, then report. They fit the orbit found here within 2 sigma, and to about 0.1 arcsec across its line of error.
2. **A27: with or without CFHT.** The CFHT positions are in their own file, `mpc/A27_T14.psv`. The 15 DECam positions stand alone. The Minor Planet Center rejects start times; the header's two times differ by 3.3 s, and the later one (shutter blades) was used.
3. Names of submitter and measurer are `[submitter]` in all four files.

## What came out on the way
- **Positions close to a chip edge are wrong by up to 0.4 arcsec.** Three subagents saw it separately with Gaia stars: about 0.08 arcsec at 15 px, 0.2 to 0.4 at 9 to 13 px. It explains why two exposures of A19 on 12 March 2018 did not fit, and part of the miss of A32 on 5 May 2018. Those three stay out by the rules written before. **Other objects of the search with places within 20 px of an edge should be checked for this.**
- 5 May 2018 is the most useful image left out for A32: with it the orbit is about ten times sharper. The rules forbid it because masked pixels lie 3.5 px from its center.
- For A27 five of 23 exposures fail a rule: three of October 2016 have a faint fixed source 0.8 arcsec away, two fail narrowly. All 23 still fit one orbit.
- A32: both codes put the places 0.02 to 0.08 arcsec west of Astra's. Not explained.
- **Time:** 38 DECam exposures against known asteroids: header times are on average 0.5 +- 0.3 s early, as the shutter's travel explains. The scatter between exposures is 1.3 s larger than expected, not explained; it was added to the errors after seeing the results. For these objects 10 s is about 0.01 arcsec.
- **Known objects:** no match for any of the three in the orbit file and daily update of the Minor Planet Center, 8.9 million isolated tracklets, SkyDex, OrbitSift and JPL. JPL is not finished for A27. The tracklet search was tested on a real one (C1M76NP). SkyBoT refused this machine.

## How independent the two codes are
Both used the same chips, masks and Gaia stars, so their agreement tests the programs, not the images. The second measurers were told only image names and places rounded to about 2 arcsec. The one for A27 had also seen the general `BRIEF.md`; it holds no place of A27. The first measurers knew the older notes.

## Files
`mpc/<object>.json`, `.md` and `_<station>.psv` (all four `.psv` pass the official ADES tools offline, submission and general schema); `mpc/second/` second code's numbers; `mpc/time/` asteroid tests; `mpc/checks/` known-object searches; `mpc/code/` programs as run in the scratch folder, with that path replaced by `.`, so they need small changes to run elsewhere. `refit_psv.py` read the final `.psv` files and found the same orbits.

Hosts that did not work from here: `astroarchive.noirlab.edu` (connection reset), `ssp.imcce.fr`, `vo.imcce.fr` and `api.skybot.imcce.fr` (no answer).
