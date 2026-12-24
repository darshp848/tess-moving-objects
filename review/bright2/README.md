# Two bright fast-range TESS peaks (S1 1-2 and S29 1-1): search for the body in DECam images (session R, measurer)

24 December 2026, 16:58 to 17:40 UTC. Private. Nothing was sent or submitted. Rules: `rules.txt` (16:58:38 UTC before any exposure list; extension 17:07 UTC before any pixel).

## Verdict by the rule

- **S1 camera 1 CCD 2 (89.7, 635.1): NO DECISION.** The Legacy Surveys viewer holds no DECam exposure on the track within 3 hours, from 20 days before to 20 days after the sector.
- **S29 camera 1 CCD 1 (874.7, -0.7): NO DECISION.** Same.
- 518 places along the two tracks, each asked in four lists (ls-dr10, ls-dr11, with and without the "cut" lists), no failed request (`find.py`). 268 different exposures cover the track places at some date (2014 to 2024), none in the right weeks.
- **Not found, not excluded.** Neither peak is confirmed from the ground, and neither is shown to be residue. I did not get one clean image with the body's place on good pixels inside either sector.

## What I did beyond the rule (extension in `rules.txt`)

**1. The two tracks fit one orbit (my own fit, TESS places only).** `tessorbit.py`, `tess_orbits.json`: six TESS places, TESS position from JPL Horizons, 20 arcsec per place, my n-body code.
Chi-square 5.6 for 12 numbers and 6 parameters. Heliocentric a 24.3 au, e 0.50, i 27.8 deg, q 12.2 au, node 77.3, distance from TESS 11.4 au (S1) and 12.0 (S29).
Each sector alone does not fix an orbit (S1: a 128, e 0.93 with a distance prior; S29: unbound). So "one body" is allowed by the TESS places; it is a lead, as the other reviewer said. It is NOT a link by the project's rule.

**2. CADC SSOIS, asked with that orbit for 2012-09 to 2026-12** (`ssois_list.csv`, `ssois_counts.json`): no exposure of any telescope inside either sector. DECam on the orbit: 2017-06 to 2017-10 (26 exposures, DES), 2018-10-22 (1, z), 2019-06-28 (1, g), 2025 (20), and 2013-14 (767, galactic bulge, useless). SkyMapper: 2016 (6), 2017 (1). Also Pan-STARRS 2012, VISTA, WISE, a few LCO and ESA-OGS frames.

**3. 2018-10-22 z (exposure 786144), 65 days after Sector 1.** Predicted place 325.8462 -40.7842, formal 1-sigma 48 x 11 arcsec.
**The place falls in the gap between chips** S25/S26 (south) and S29 (north); the gap is 41 arcsec wide in Dec and the orbit is known across it to 6 to 11 arcsec, so every variant of the orbit I tried lands in it.
32% of the search region (3 sigma + 20 arcsec) is on pixels. Nothing there: 8 bright sources, all Gaia stars, galaxies or present on another night (`search_2018-10-22.json`). **No decision.**

**4. 2019-06-28 g (exposure 868085), between the sectors.** Predicted place 344.3470 -36.6824, 1-sigma 259 x 16 arcsec. Chips S11, S17, S18 hold **86% of the search region** (797 x 68 arcsec half-axes). The image reaches S/N 20 at g 22.1.
**No star-like source of g 19.6 to 22.0 is there that is absent from Gaia, clean in the data-quality mask and absent on another night** (72 bright sources examined, all explained; `search_2019-06-28.json`).
A body of V 20.1 to 20.5 would be g about 20.5 to 21.0, S/N 50 or more. So on that night the body was not within 3 sigma of the one-body orbit on those pixels. Possible readings, which I cannot separate:
 - the two peaks are not one body (then this prediction means nothing, and each peak stands as before);
 - they are one body but the TESS places are worse than 20 arcsec (the fit then allows a wider strip than I searched);
 - it sat in the 14% of the region in chip gaps.
This is the one piece of evidence I have, and it leans against the one-body orbit as fitted. It says nothing about either peak being real.

**5. 2017.** The one-body orbit is known to only 770 to 840 arcsec (1 sigma, along the track) in 2017, a strip of several chips. A same-night pair search on 2017-09-22/23 (three exposures, displacement predicted by the orbit; `pair_search.py`, `pairs_2017-09-23.json`) found no pair, but the chips I could list cover only part of the strip and overlap only in part. **Not a test.** The 23 other 2017 exposures were not searched.

## Known objects

JPL sb_ident (W84, 2 arcmin) at the two false candidates of 2019-06-28: nothing (asteroids and comets; `sb_ident_2019_candidates.json`). No real candidate exists, so there is nothing more to identify. No known asteroid brighter than V 21.5 lies on the three searched chips at their times (`control_known.json`), so I have **no control with a real mover** for this search.
Stand-in control: 61 of 63 (2019, S18) and 114 of 119 (2018, S25) faint Gaia stars with S/N of 20 or more pass my shape and mask tests (`control_stars.json`).

## Mistakes, with file and line

1. **Mine, fixed.** The first 2019 search gave two "candidates" (g 19.60 at 344.345190 -36.663971 and g 20.95 at 344.503550 -36.627410). Both are cosmic-ray tracks: one is flagged in the data-quality mask, the other is a curled track that a Gaussian width test did not reject. I had not used the mask. I refitted the orbit with each and searched 2017 images on those orbits before I looked at their pixels: wasted work, and those 2017 results are void. Fixed in `ext_search.py` lines 66 and 71 (mask, elongation, PSF-fit chi-square). The first run is kept as `search_2019-06-28_first_run_no_mask.json`; `orbit_c1.json` and `orbit_c2.json` are the void refits.
2. **Mine.** `pair_search.py` line 31 samples the strip every 240 arcsec and asks only layer ls-dr10; it found 2, 4 and 1 chips for the three exposures, which cannot be the whole strip. The pair search is therefore incomplete.
3. **Rule not met in full:** the Legacy Surveys catalogue could not be asked (Data Lab returned database errors all evening). Gaia and the forced test on another night stood in, as the rule allows.
4. Magnitudes in the search are from Gaia G and BP-RP through a relation I fitted today on other fields (`gaia_to_decam.json`, scatter 0.02 to 0.06 mag), not from a catalogue of these fields.
5. In the task text the track places are "good to about 20 arcsec". My one-body fit leaves TESS residuals of up to 27 arcsec with nothing else in the fit, and 40 to 50 arcsec at the ends of the S1 track when a ground point is forced in. The end points of the tracks may be worse than 20 arcsec.

## Other public routes (not used)

- The DECam exposures of the list above are at NOIRLab's archive (`astroarchive.noirlab.edu`), which does not answer from this machine. With whole exposures (all chips, masks) the 2017 strip and the 2025 exposures can be searched properly.
- SkyMapper (2016, 2017; 100 s, too shallow for V 20.5 except in the best frames) is at the SkyMapper archive, not tried.
- Both fields are south of ZTF and Pan-STARRS coverage that goes deep enough (Dec -35 to -42); ATLAS is too shallow.
- The surest test is a new image: the one-body orbit gives a strip for any date (`ext_predict.py`), and each single-sector track gives its own.

## Not checked

- 23 of the 26 DECam exposures of 2017, and all 20 of 2025.
- Each peak on its own orbit (not one body): no image search was made for that case outside the sector windows.
- The TESS pixels themselves. The other reviewer's numbers were taken as given.
- No real moving object went through my search code as a control.
