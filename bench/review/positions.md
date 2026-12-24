# Review of the comparison of positions in telescope images

24 December 2026, 22:57 to 23:03 UTC. By an AI session that did not build the comparison. No astronomer has checked it. Nothing was sent.
Read: `bench/positions/` and the work files in `/opt/b/pos` (not changed). My tests are in `/opt/b/review/p`. All numbers below use the 80 common images on 26 exposures.

**In short:** "no difference shown" stands, and the outside programs were treated fairly. Three statements in the README are stronger than the data: on the star tie, on "no factor", and on the test's power.

## Findings, most serious first

**1. "Our errors need no factor" holds only as an average over the two axes. Changes the wording.**
- Within 1 stated error, C1: east 62%, north 80%. C2: 64% and 78%. The expected share is 68%. The outside run: 61% and 72%. East is low because of the lean, and north is high. The table averages the two to 71%.
- With the east lean removed, east rises to 69% (C1), 72% (C2) and 65% (outside).
- JPL's error makes up about a third of the total variance. So the test cannot separate the two well. I fitted a factor for our own error and one for JPL's together:

| | our own error times | JPL error times |
|---|---|---|
| C1, no lean allowed | 0.95 [0.75, 1.15] | 0.90 [0.50, 1.30] |
| C1, lean fitted | 1.05 [0.90, 1.20] | 0.25 [0.00, 0.85] |
| C2, lean fitted | 1.00 [0.85, 1.15] | 0.35 [0.00, 0.80] |
| outside, no floor, lean fitted | 1.05 [0.90, 1.25] | 0.70 [0.30, 1.00] |

- Fair wording: "No factor is needed on this sample. A factor up to about 1.2 is not excluded, and there is a shared lean of 0.02 arcsec east that the 0.02 floor just covers." That lean does not average out over many nights, so a floor per position does not protect an orbit from it.

**2. The hint that our star tie is better is noise. Remove it.**
- I ran SCAMP again on the stored catalogs with other permitted settings. The outside scatter divided by C1's then goes from 0.95 to 1.07:

| SCAMP setting | scatter | against C1 |
|---|---|---|
| third degree (as used, the default) | 0.047 | 1.06 |
| second degree | 0.044 | 1.00 |
| fourth degree | 0.045 | 1.02 |
| third degree, 0.05 pixel added to each star's error | 0.042 | 0.95 |

- The plain root mean square is 0.052 to 0.053 in all of these. The robust scatter jumps because it is a median of few numbers.
- In root mean square, swapping the tie changes the result by only 2% (0.983 [0.966, 0.998]).
- SCAMP's chi2 against Gaia is about 4 per degree of freedom: the errors of bright stars are too small, so a few bright stars carry the solution. An added error for each star is a fair choice for a user. It should be mentioned; it does not change the verdict.

**3. The chosen scatter measure could hardly have shown a 10% difference. Say so.**
- The range of the robust ratio is about +-20%, twice the margin in the rules.
- The root mean square is sharper here, as there are no wild points. With a bootstrap over exposures: outside / C1 = 1.03 [0.98, 1.09]; outside / C2 = 1.06 [1.01, 1.10]; C2 / C1 = 0.98 [0.95, 1.02].
- So the outside run is at most about 10% worse than ours. Against C2 the range leaves out 1, but the difference is under the 10% margin. By the rules it is still "no difference shown". This measure was chosen after the data were seen, so give it as an extra only.

**4. The east lean is real in this sample, and I found no set-up fault that explains it.** C1 +0.021 +- 0.005 arcsec, outside +0.022 +- 0.005 (bootstrap over exposures, a clock error fitted at the same time). Tested as causes:

| Possible cause | Test | Result |
|---|---|---|
| clock or mid-exposure time | fitted from the motion of each asteroid | 0.6 +- 1.8 s; no |
| Gaia carried to the date | against astropy, 1,006 stars on one chip | agrees to 0.001 mas; no |
| apparent instead of astrometric place, light time | would give arcseconds; Horizons quantity 1 is the astrometric place | no |
| pixel convention, readout direction | N chips +0.032, S chips +0.019 (+-0.011) | no change of sign; no |
| colour of the air | before the meridian +0.017, after it +0.034 (+-0.012) | no change of sign; not the main cause |
| faint against bright | V under 22 +0.030, over 22 +0.018 | no |

  Along the ecliptic it is +0.020 east and -0.011 +- 0.005 in latitude. In the 30 images with JPL east errors under 0.027 it is +0.015 +- 0.011, otherwise +0.027 +- 0.013. This fits a lean in the orbits but does not prove it.
  Best next test: brighter numbered asteroids (V 17 to 20) on the same chips. SExtractor has already measured them, and JPL knows them far better. If the lean stays, it is in the images or the tie; if it goes, it is in the orbits. It needs only places from Horizons. I did not run it, because my task allows no such queries.

**5. C2 leaves out the parallax of the Gaia stars. Too small to change a number here.**
- `a24_measure.py` corrects for proper motion only; the word parallax does not occur in it. C1 and the outside run apply it. The typical parallax of the stars is under 1 mas, against stated errors of 20 mas and more. Mend it before using C2 in fields with few, near stars.

**6. The blend cut removes some asteroids because of themselves.**
- For 440140 and 671934 the "blend" lies 0.03 and 0.06 arcsec from the asteroid and has nearly its magnitude. This is probably the asteroid itself, caught in the DR10 catalog. The cut is the same for all codes, so it is not unfair. It costs a few good images.

**7. Small settings not listed.** PSFEx got `SAMPLE_IMAFLAGMASK 0x00ff` (default 0), so stars touching any masked pixel are not used for the star shape. That is sensible, but belongs in the list of choices.

## What holds up
- **SExtractor's threshold.** The change from 1.5 to a computed value was right and helps the outside side: 69 measured before, 82 after. Both runs are given.
- **SCAMP without pattern matching** is right for chips that already have a good sky solution. A first-degree solution fails badly, so the third-degree default is a sound choice. Weights, gain and pixel origin are consistent.
- **The stated outside error** (star-shape fit plus star tie) is reasonable. The tie part is only 0.003 arcsec, so its exact form does not matter. Showing it with and without our 0.02 floor is fair: a floor helps any code.
- **Choice of images.** Fixed seed, chosen by calculation. All codes get the same rough place and the same search radius. No code gains from the set of common images: the misses are 5, 4 and 4.
- **Codes against each other:** 0.004 to 0.010 arcsec apart. That supports the use of the outside run as a third opinion.

## Not checked
JPL's own error estimates against an outside source; whether positions from these same exposures are part of JPL's orbits (likely for some, and it would make all codes look slightly better); photutils; other forms of the star shape in PSFEx; the other `mpc-*` codes.
