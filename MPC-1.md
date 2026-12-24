# MPC-1: positions of A2, A13 and A14 for reports

Session mpc-1, branch `mpc-1`, 24 December 2026. Made by AI sessions (Claude); no astronomer has checked it. **Nothing was sent to the MPC (also not to its test page) or to anyone else.** The owner decides.

| Object | Verdict | Positions, nights | rms per axis | Largest difference between the two codes | Main doubts |
|---|---|---|---|---|---|
| **A2** (TMOA02) | ready, with named doubts | 21 on 14 nights, 2009 to 2024 (SDSS, Pan-STARRS 1, Dark Energy Camera) | 0.081 arcsec | 0.032 arcsec | eight positions have S/N under 6.5; for four positions the second code gives S/N under 5; no mask file for some images |
| **A13** (TMOA13) | ready, with named doubts | 10 on 7 nights, 2015 to 2017 (Mayall, Bok, CFHT) | 0.046 arcsec | 0.052 arcsec | arc of two years only; a hint of a 13 s clock error in one Mayall image; no time test on 3 February 2017 |
| **A14** (TMOA14), a Centaur | ready, with named doubts | 21 on 5 nights, December 2009 and December 2018 (CFHT, Bok) | 0.025 arcsec | 0.142 arcsec as first measured; 0.093 after a fault in the second code was mended | two groups of nights nine years apart; weak time test at CFHT |

"rms" is the scatter around one orbit fitted to these positions alone, without TESS. No residual is over 3 sigma. For each object: `mpc/<object>.md` (read this first), `.json` (all numbers), one `.psv` draft per station. All seven drafts pass the MPC's official ADES file check offline; copies with a broken place or an empty time fail it, as they should. The check does not test whether the contents are right.

## What was done
- `mpc/RULES.md` was pushed at 21:04 UTC, before this session opened a pixel. It was written after reading the old notes, so it is not blind.
- Each object was measured from the archive images by one subagent, and again by another with its own code. The second got only image names and rounded places, and says it kept to that. It is the same AI model, with the same images and the same Gaia stars, so shared errors stay possible.
- Orbits: `mpc/code/orbit.py`, tested on three known distant objects against JPL Horizons (0.0001 arcsec). TESS agrees with all three orbits. For A14 the ground orbit alone is loose there (13 to 45 arcsec), so its agreement says less.

## What was found on the way
1. **Pan-STARRS times in the older notes of A2 are 34 to 35 s too late.** The header time of the single images (warps) is TAI, not UTC. Eight measurements of known asteroids show it (offset -0.5 +- 1.2 s with TAI). Other objects with Pan-STARRS positions in this project may have the same error. We did not check them.
2. **Six claimed images did not pass the rule although the source is seen or suspected there:** A2 DECam 2 September 2018 (bad columns beside it); A13 26 January 2016 (too narrow, perhaps a cosmic ray) and 20 March 2017 (slightly too wide); A14 CFHT 1147810 and 1147815 (chip edge); A2 Pan-STARRS 21 August 2010, 09:08 (S/N 4.4). They are listed with numbers in the `.json` files.
3. The second code of A14 had a fault in its fit (steps of 3 to 5 pixels). Its first values stay in the file; the cause is in `mpc/work/A14_differences.json`. The writer of the first code found it, so this test is not independent.

## Known objects, checked on 24 December 2026
- No match for any of the three in: the MPC orbit file and daily update (every orbit moved to each night with planets included), the MPC file of isolated tracklets, 43,400 positions of OrbitSift and Giorgi, the SkyDex files, JPL's comets. Each list was tested on a known case or against Horizons, except the search of distant orbits along the path and the OrbitSift and Giorgi positions.
- A limit: an orbit in the MPC file that is wrong by more than about 2.5 degrees at the date is missed. Lists that others keep closed are not covered.
- **Services by night** (`mpc/work/known_services.json`). JPL's identification service answered for 13 of 30 nights and timed out for the rest. SkyBoT answered for 21 of 30. For 25 nights at least one of them answered. Neither did for A2 on 10 November 2009, 16 August and 16 September 2010 and 24 October 2013, or for A13 on 6 February 2016 (a night that is not reported). Our own pass through the MPC orbit file covers all 30.
- Nearest objects named by them: for A13 on 24 November 2015 the Trojan 2008 GG46 at 57 arcsec; for A2 on 13 October 2018 2022 UD86 at 130 arcsec (SkyBoT only; JPL Horizons puts that object 57 degrees away). All others are 159 arcsec away or more. None is one of our objects.

## Not done
- NOIRLab's archive did not answer; DECam, Bok and Mayall images come from the Legacy Surveys viewer or from copies on branch `archive-hunt`.
- The Pan-STARRS positions rest on resampled images. The raw exposures are not public, as far as we know.
- Mt Lemmon and ZTF nights are sums of images and are not reported.
- Whether the MPC accepts archive positions of this kind from other people's surveys was not asked.
- The field for the instrument mode is not tested by the MPC's file check. SDSS is a drift scan; the draft says CCD.
- The names of submitter and measurer are left as `[submitter]`.
