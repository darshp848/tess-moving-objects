# Ground-archive lookup (worker B)

`archives.py` takes a position, time and motion, an orbit, or a JPL name. It lists the exposures that cover the object and fetches cutouts. Needs numpy, astropy, requests.

```
python archives.py --motion RA DEC MJD ARCSEC_PER_H PA --drate 0.05 --dpa 0.5 --days 15 --cutouts 5
python archives.py --name "2005 RL43" --archives ztf decam
```
Output: a table and `exposures.json`. Each row has archive, image, MJD, filter, position, `spread` (half-width of the position error in arcsec) and, for cutouts, the S/N in a 1.5" aperture and the same at four places 8" away.

## Routes (all open without login, tested 24 December 2026)
| Archive | Exposure list | Pixels |
|---|---|---|
| ZTF | CADC SSOIS | IRSA cutout service (the IRSA metadata search timed out or dropped the connection) |
| Pan-STARRS1 | CADC SSOIS | warps on the public MAST S3 bucket, HTTP Range |
| SkyMapper | CADC SSOIS | SkyMapper DR4 cutouts |
| DECam | CADC SSOIS | Legacy Surveys DR10 viewer, else Data Lab. The NOIRLab archive itself resets the connection, so exposures outside DR10 are listed without pixels |

SSOIS also returns CFHT and Subaru HSC exposures (listed only).

## Method
Motion becomes a family of two-body orbits: nine distances over the range that gives a bound orbit, zero radial speed, and the corners of the rate and angle errors. The rate must be the change of astrometric positions (a track measured against catalog stars is).

## Tests (known Centaurs, positions from JPL)
Two-body positions agree with JPL to 0.3" at 100 days and 4" at 1 year (2005 RL43).

Motion only (`test_motion.py`): given one position, rate and direction, with 1% and 0.5 deg allowed error, 40 days either side. All 232 true exposures were listed, all inside the stated spread.
| Object | true / listed | median error 0-5 d | 5-15 d | 15-40 d |
|---|---|---|---|---|
| 2008 FC76 | 30 / 106 | 0.4" | 70" | 841" |
| 2005 RL43 | 47 / 83 | 1.2" | 4" | 30" |
| 2010 TY53 | 43 / 47 | 1.1" | 16" | 50" |
| Bienor | 19 / 21 | 1.8" | 7" | 91" |
| 2013 PH44 | 93 / 95 | 1.8" | 8" | 33" |

The input rates here came from JPL and had no noise added. A TESS track has a position error of several arcsec, so add that.

Cutouts at the JPL position (`test_known.py`):
| Archive | Object, V | Measured | S/N per image | Combined | Combined, 8" away |
|---|---|---|---|---|---|
| ZTF r | 2008 FC76, 20.1 | 14 of 14 | 1.6 to 48 (the 48 is a star) | 38 | 1.4 |
| ZTF g, r | 2005 RL43, 21.9 | 23 of 24 | -1.6 to 3.5 | 6.9 | not measured |
| DECam | 2005 RL43, 21.9 | 3 of 14 | 14 to 27 | 33 | -0.8 |
| DECam | 2013 PH44, 21.5 | 5 of 14 | 13 to 25 | 45 | 0.5 |
| DECam | 2010 TY53, 20.1 | 5 of 14 | 38 to 89 | 141 | 0.4 |
| SkyMapper | Chariklo, 18.5 | 10 of 12 | 1.8 to 14 | 22 | 2.6 |
| Pan-STARRS1 | 2005 RL43, 21.8 | 3 of 14 | 3.4 to 5.0 | 7.4 | not measured |

## Limits
- Stars are not subtracted. A high S/N in one image can be a star. Look at the cutout and at other nights.
- Beyond about 15 days from the TESS track the position error grows to arcminutes. Use a two-sector orbit from worker C's tool, or search the area.
- Pan-STARRS1 warps have many gaps, so most listed exposures have no data at the position. About two thirds of listed DECam exposures had no reachable pixels.
- SkyMapper single exposures are too shallow for objects at the TESS limit.
- Magnitudes come from a small aperture and are rough. Queries send the assumed orbit to CADC.

# ZTF stack along an uncertain track

`ztf_stack.py` stacks ZTF difference images over position, velocity and distance errors of a track. `peak_check.py` does this for a TESS peak (sector, camera, CCD, pixel, speed) with TESS parallax included. It needs the lead's `search` package.

```
python tools/b/peak_check.py 19 1 1 1027 1162 8.74 1.03 1828.58
```
`sn` is the best S/N inside the position error. `off_max` is the best of 24 equal regions beside it, `lim5` the 5-sigma r magnitude of the stack, `track` the S/N per image. Compare `sn` with `off_max`, and check that no single image carries it.

Test (`test_stack.py`, results in `results/part-b/ztf_stack_test.jsonl`): 23 known far objects at their brightest in Sectors 14 to 26, start position and speed blurred by 6" and 0.4"/day per axis, plus an empty place 200" away.
- 15 had enough images. All 10 with V below 21.1 were found on the right track (S/N 6.9 to 17.7).
- Fainter: 2005 RL43 (V 21.8, 21 images) found at S/N 9.0. 2013 PH44 (21.3) at S/N 6.5 but 4" off the track. 2011 OD16 (21.9), 2001 SQ73 (22.5) and 2002 QX47 (22.8) not above the noise, although the first two peaks lay on the true track.
- Empty places: S/N 2.8 to 5.5 (15 places). The best of 24 regions was 4.2 to 8.6.
- So S/N 8 or more in at least three images is a likely detection. 5.5 to 8 is open. Below 5.5 is nothing, and only counts against an object clearly brighter than `lim5`.
- The other 8 had fewer than 3 usable images, or were south of declination -25. ZTF does not cover the south.

Changes at 09:35 UTC, after a review note: positions are now from Palomar, not the Earth's centre (0.07" from JPL). `peak_check.py` allows radial speeds up to 0.9 of escape speed. `--inject R` puts one source of r magnitude R in each control region and lists S/N and distance from the true track. Always run it before reading "not found" as evidence. The batch test above was made before these changes; only 2007 RG283 was repeated (S/N 13.0).
