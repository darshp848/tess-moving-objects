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
