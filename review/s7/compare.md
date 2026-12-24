# S7 1-4 peak (783.8, 1741.8): my numbers against session F's and worker E's

Session R, 24 December 2026. My positions were frozen at 15:48:17 UTC (sha256 in `README.md`); F's measured positions and orbit were opened at 15:58 UTC
(`origin/fable-followup:results/followup/s0007_1_4_784_1742_F.json`). Code `compare.py`, numbers `compare.json`. Mine minus F, arcsec.

| image | filter | dRA*cosDec | dDec | my 1-sigma | dt (s) | my S/N / F | F status |
|---|---|---|---|---|---|---|---|
| c4d_191211_083330 | z | -0.001 | -0.007 | 0.053, 0.052 | +0.05 | 11.1 / 9.5 | ok, counts True |
| c4d_191211_083824 | z | -0.064 | +0.008 | 0.056, 0.061 | +0.06 | 10.2 / 9.3 | ok, counts True |
| c4d_200131_040102 | g | -0.093 | -0.014 | 0.123, 0.124 | +0.06 | 5.5 / 5.6 | ok, counts False |
| c4d_200131_040201 | g | - | - | - | - | 6.0 / - | ok |
| c4d_200203_055720 | g | +0.050 | +0.029 | 0.058, 0.068 | +0.07 | 10.2 / 8.6 | ok, counts False |
| c4d_200203_055819 | r | -0.118 | -0.016 | 0.027, 0.030 | +0.06 | 17.6 / 17.6 | ok, counts True |
| c4d_200317_031814 | r | +0.074 | +0.099 | 0.028, 0.028 | +0.07 | 20.4 / 19.3 | ok, counts True |
| c4d_200317_032001 | r | -0.091 | -0.103 | 0.032, 0.026 | +0.06 | 23.3 / 19.6 | ok, counts True |
| c4d_230123_064701 | g | +0.102 | +0.032 | 0.040, 0.039 | -1.84 | 16.7 / 17.6 | ok, counts True |
| c4d_230128_062242 | g | -0.025 | +0.005 | 0.050, 0.049 | -3.28 | 19.8 / 15.3 | ok, counts True |
rms difference RA 0.078 Dec 0.050 arcsec, largest 0.118, mean -0.018 +0.004
F ground points used in orbit G, against my ground-only orbit:
  DECam VR 2016-03-03 (NSC, 2 exposures)   F minus my orbit -3.47 +2.39 arcsec; my prediction 1-sigma 2.57 1.77; chi2 1.83 for 2 (0.1 arcsec added for the F point)
  DECam r 2020-02-03                       F minus my orbit +0.02 +0.04 arcsec; my prediction 1-sigma 0.02 0.02; chi2 0.19 for 2 (0.1 arcsec added for the F point)
  DECam r 2020-03-17                       F minus my orbit +0.03 -0.03 arcsec; my prediction 1-sigma 0.02 0.02; chi2 0.15 for 2 (0.1 arcsec added for the F point)
  DECam VR 2015-03-08 (NSC), not used by F F minus my orbit -4.89 +3.44 arcsec; my prediction 1-sigma 3.64 2.51; chi2 2.03 for 2 (0.1 arcsec added for the F point)
my 10 positions + the NSC 2016-03-03 catalogue place (0.15 arcsec): chi2 16.47 for 16 dof; elements {'a': 47.751, 'e': 0.0664, 'i': 30.7775, 'q': 44.5824, 'node': 266.9071, 'r': 45.5434}
state at F epoch JD 2458503.6294 TDB
  F orbit G (TESS + 3 ground): [-1.8332329e+01  4.1469715e+01  4.6980525e+00 -1.9291825e-03
 -8.0980034e-04 -1.5540010e-03]
  mine, ground only (10 pos): [-1.8333365e+01  4.1472116e+01  4.6983103e+00 -1.9254607e-03
 -8.1830648e-04 -1.5548878e-03]
  mine minus F: [-1.0361396e-03  2.4006426e-03  2.5785833e-04  3.7218325e-06
 -8.5061387e-06 -8.8677615e-07]
  mine + NSC 2016 minus F: [-4.1866664e-05  3.8417957e-04  1.1569071e-04  1.8911244e-06
 -4.9185587e-06 -6.7235390e-07]
elements  F G: {'a': (47.5896, 0.1386), 'e': (0.0642, 0.0104), 'i': (30.8597, 0.0063), 'q': (44.5367, 0.3688), 'node': (267.0035, 0.0076), 'peri': (262.9954, 6.5667), 'r': (45.5769, 0.0068)}
elements mine: {'a': 47.7518, 'e': 0.0675, 'i': 30.777, 'q': 44.5301, 'node': 266.9064, 'r': 45.5444} (barycentric; F may be heliocentric)

## What it says

- **Positions:** mine and F's differ by up to 0.12 arcsec (rms 0.08 in RA, 0.05 in Dec). That is inside F's stated 0.25 arcsec, but 2 to 4 times my own errors for the bright images
  (2020-02-03 r: -0.118 arcsec in RA against my 0.027). The two 2020-03-17 chips differ in opposite directions (+0.07, +0.10 and -0.09, -0.10), which points to a per-chip calibration (the header WCS) on F's side rather than noise.
  My two images of that night agree with each other and with my orbit to 0.04 arcsec. I did not read F's measuring code to confirm the cause.
- **Times** agree to 0.07 s for 2019 and 2020. For the two 2023 images F is later by 1.8 and 3.3 s (0.003 arcsec of motion; no effect). Cause not looked into.
- **c4d_200131_040201 (g, 35 s):** I find the object at S/N 6.0; F's record has no source for it.
- **Orbits.** F's orbit G is fitted to 9 TESS places plus 3 ground places (2016-03-03 from the NSC catalogue, 2020-02-03, 2020-03-17), each ground place with 0.25 arcsec. Mine uses 10 ground places from 6 nights and no TESS.
  Elements: F a 47.59 +- 0.14, e 0.064 +- 0.010, i 30.860, node 267.004, r 45.577; mine (barycentric) a 47.75, e 0.068, i 30.777, node 266.906, r 45.544 (at different epochs; i and node differ by about 0.1 deg, as heliocentric and barycentric elements do).
  Worker E (ZTF stacks): a 47.61, e 0.066, i 30.86, node 267.00, r 45.58. The same object in all three.
- F's 2020 ground places lie 0.02 to 0.04 arcsec from my orbit. F's 2016 NSC place lies -3.5, +2.4 arcsec from my orbit's prediction (my error 2.6, 1.8; chi-square 1.8 for 2); the 2015 NSC place -4.9, +3.4 (chi-square 2.0). With the 2016 place added my fit gives chi-square 16.5 for 16.

## Mistakes and weak points, with file and line

1. **F's chi-square has no power.** `s0007_1_4_784_1742_F.json`, key `orbit_G`: chi2 1.67 for 18 degrees of freedom, p 0.9999997; `chi2_ground` 0.04 for 3 places. The assumed errors are several times too large (0.25 arcsec on places that are good to 0.03 to 0.06), so "one orbit fits" was not really tested there. My fit with real errors does test it and passes (14.7 for 14).
2. **"An orbit with no ZTF image" is true, but orbit G is not ground-only:** it contains the TESS track (rule T8 d, `s0007_1_4_336_1813_rules_F.txt` at commit 3048a5c, line 86 on). So F's orbit could not by itself show that the ground object is the TESS peak. My ground-only orbit does.
3. **F's TESS residuals drift** (same key, `resid_arcsec`): dE runs from -3.5 to +5.3 arcsec across the sector and dN is +1.8 to +4.4 throughout. That is up to 0.25 px, in line with my 0.40 px offset. Not an error, but the TESS places are not centred on the orbit.
4. **2016-03-03 rests on a catalogue, not pixels** (`T8_nsc_nights` in the same file; F's own entry for `c4d_160303_024959` says "place not on a CCD of this exposure in DR11"). The claim "three DECam nights" should say that one of them is an NSC catalogue source of VR 22.2, 1.1 arcsec from the predicted place. I could not check it.
5. **Worker E** (`origin/survey-e:results/followup/s0007_784_1742.md`, line 5): "confirmed ... under the third version of the rule"; two earlier forward tests failed (lines 25, 26) and the rule was changed twice. E says so openly. The DECam nights make this no longer matter for the object, but the ZTF result alone was weaker than the word "confirmed" suggests.
6. **Mine:** none found this time. My 2023-01-23 position has a neighbour within 1.5 arcsec (see README).

## Were the rules committed before the results? (git committer dates, UTC, 24 December 2026)

- F: rule T8 for this peak, text stamped 13:30:12, commit 3048a5c at 13:30:21 ("rule T8 for p2 before its pixels"). First result for it: commit 348fbf9 at 13:58:13; report 4ff949f at 14:15:21. **Rule first.**
- E: rules file first committed 12:03:11 (8f7f45c, "before any image"); amended 12:10, 12:27, 12:32, 12:48; this peak's ZTF result 13:09:24 (999bb9c). Rule first each time, but amended after failures on the other peak.
- Mine: `rules.txt` 15:32:47, first pixel after that.
- I can see commit times only, not push times.
