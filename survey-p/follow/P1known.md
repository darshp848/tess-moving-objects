# P1 against known objects

25 December 2026, 05:33 to 05:39 UTC. Known-object desk, an AI program; no astronomer has checked it. Nothing was sent to anyone.

**Verdict: no listed object, reported object, isolated tracklet or signal of our own matches the two-sector orbit, on this date.** The orbit rests on two TESS peaks only (S83 1-4 fast z 11.0, S70 1-3 fast z 11.5). If the link is wrong, this check says nothing about either peak. The Mt Lemmon images did not show P1 (`SIGNALS.md`); this check does not change that.

## Orbit (own code, three places per track, 12 arcsec each)
Chi2 1.3 for 12 numbers less 6. Heliocentric, JD 2460559.5: a 19.0 au (95% 16.5 to 24.8), e 0.56 (0.47 to 0.69), i 7.55 (7.52 to 7.60), node 283.8, q 8.4 (7.8 to 8.8), r 8.7. It agrees with `match_s0070_1_3.json` (a 19.3, e 0.566, i 7.56).

| Date | RA, Dec | 1 sigma of the place, along the path |
|---|---|---|
| September 2018 | 291.8, -20.6 | 4.2 deg |
| September 2020 | 308.2, -15.1 | 2.5 deg |
| September 2022 | 330.34, -5.42 | 0.6 deg |
| October 2023 | 343.316, +1.056 | 8 arcsec |
| September 2024 | 1.053, +9.566 | 9 arcsec |
| September 2025 | 20.08, +17.44 | 0.9 deg |
| September 2026 | 40.5, +23.4 | 2.4 deg |

Across the path the error is 7 to 25 arcsec from 2020 to 2026. Before about 2018 it grows to 7 and 8 deg along the path, so the check is weak there.

## Lists
| List | Result |
|---|---|
| MPC orbit file of 24 December 2026 (1.6 million) and JPL comets, by place | 3 October 2023: nearest 2019 TB52, 246 arcsec, an asteroid at 2.3 au; nearest beyond a 5.5 au 2025 NY670, 22 arcmin, at 47 au. 18 September 2024: 2016 RY65, 280 arcsec, at 1.8 au; 2025 NB549, 45 arcmin, at 38 au |
| Same, by plane and size (a within 30%) | Nearest plane 2025 NK50, 1.6 deg, but a 14.7, e 0.70. None is near on the sky |
| JPL identification service, Earth's centre, box +-360 arcsec | 18 September 2024: nothing. 3 October 2023: three asteroids of the main belt, 245 to 398 arcsec away; two of them are also the nearest in our own run, to 1 arcsec |
| 9,304 short-arc and published objects at their own dates | None within 4 sigma. The best joint fit misses by far (chi2 over 60,000) |
| 1,995,591 isolated tracklets, 2010 to 2026 | 381 lie in the 4 sigma band, two of them move roughly like the orbit (June 2010, June 2014). Neither can be joined to the TESS places (chi2 569 and 747). Ten shifted bands have 0 to 6 such cases, so two is chance. **None from 2015 to 2026** |
| OrbitSift v6 and Giorgi, 42,057 positions | None within 4 sigma |
| SkyDex of 25 December 04:42 UTC, 1,262 tables, 112,644 positions | One position within 4 sigma (3.1): June 2019, 7 deg along the path, an older place of an object that Rubin reported and the MPC lists. Those are compared by place above |
| 3,193 reported orbits (SkyDex, Giorgi, DTN and others) | One within 30% in size and near in plane: Z071, 5 deg off, i 3.5 |
| Han et al. (arXiv 2611.18452) | None listed on S83 or on S70 1-3. All are 24 au or more away |

**Our own signals.** A8 (a 8.8, i 12.4), A9 (backward orbit) and A17 (a 12.2, i 19.8) are 95 to 165 deg away in September 2024. **A10 has nearly the same orbit plane (0.6 deg), but it is another object:** q 5.1 au against 7.8 to 8.8, and 145 deg away on the sky. A30 has no orbit file here; its tilt is 18.8 deg and its a 8.8 au, so it does not fit.

## Not covered
- Tracklets of one position; tracklets with a listed magnitude outside 19 to 24.
- Before 2018 the error band is long and only roughly an ellipse.
- A12, A20, A22, A23, A25, A31 and A32 (no orbit here); lists held back by other teams; MPEC texts; image archives.

Code: `survey-p/desk/link_check.py`.
