# Following up a TESS peak

What worked for peaks 3 and 4, in the order that saves time. Script: `search/followup.py`. Every query is read-only. Nothing is submitted without the owner's yes.

## 0. Before anything
- Use the hit from the peaks file, with its `tx`, `ty`. The WCS must be the corrected one (`load.get_wcs`, 24 December, 09:05 UTC or later).
- Write the rule and the predicted places to a dated file **before** opening pixels. Use windows that share no images for separate tests.
- Keep each process under 2 GB. Do not call `orbit.targeted` with `nmax` above 60,000: a run with 200,000 took about 10 GB and was killed.

## 1. One sector
```
export OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 SUPP=/path/supp.json ITF=/path/itf.txt.gz
python -m search.followup data/s0019_1_4 slow 71.9 1900.3 OUT orbit sectors known archives
```
- `orbit.json`: read `r`, `i` and `backward_share`. One sector does not measure a and e.
- `sectors.json`: `frac` is the share of allowed orbits on the CCD, `len_px` and `wid_px` the region.
- `known.json`: `near` lists catalog objects within 2 deg. `poor_orbit_passes` is only a warning: many poor orbits cross any place. To exclude one, compare its place on the date it was last observed with the peak's orbit then.
- `archives.json`: image lists. ZTF comes from IRSA. **CADC SSOIS misses whole months of ZTF; do not use it for that.**

## 2. A second TESS sector (most useful step)
1. Take the CCD with the largest share and V no fainter than in the first sector.
2. Run the normal blind search there. Look for a hit in the predicted box with a matching speed.
3. `joint.posterior([F1, F2], [hit1, hit2], S1)`. Both S/N values should stay close to those of the single hits.
4. **No hit in one sector is not the end.** Peak 4 was missed in S59 because its path crosses many stars. With an orbit from two sectors, sum along the path (`joint.Far`) and compare with shifted copies.
5. Copy the joint result to `OUT/orbit.pkl` as `pickle.dump((hit, S), ...)`. Later steps then use it.

## 3. Ground images
| Case | Step | Notes |
|---|---|---|
| Declination below about +33, away from the Milky Way | `archives dig` | Legacy Surveys single exposures (mostly DECam). Best route: real positions. One exposure can show a cosmic ray or an asteroid, so ask for two nights on one orbit |
| North or Milky Way, one sector only | `archives ztf` | Stack over +-16 and +-32 days. Reaches r of about 21.6 to 22.0 |
| North or Milky Way, two or more sectors | `archives ztfyears` | All ZTF seasons on one orbit. Reaches much deeper. Needs an orbit good to about 1 arcmin over years |
| CFHT listed | by hand | Cutouts from CADC. Reject cosmic rays first. Scripts `cf1.py`, `cf2.py`, `cf3.py` in `code/` |

A detection means one of these:
- Two or more nights with S/N 5 at the predicted place, nothing there on other nights, and one orbit through all positions.
- `ztfyears`: `predicted` has p below 0.01. Those images were not used in the fit. The `first` value alone is not a test, because the orbit was fitted to it.

Then refit, predict further images, and test again. Give the result to a reviewer who has not seen the work.

## Traps we fell into
- **Times.** Lists differ: IRSA `obsjd` is the start of an exposure, CADC SSOIS gives the middle. Check against the image header.
- **Nearly blank difference images** gave a false p of 0.006 on peak 3. `ztf_stack` now drops images with an odd noise level and limits any image to 15% of the weight.
- **Star drift.** Frames are not registered, so stars move 0.1 to 0.2 px in a sector. `orbit.drift` corrects the orbit fit.
- **Brightness.** `vet.py` assumes V - T = 0.65. A red object has about 1.2, so its V is fainter than printed.
- **Seen on the same images.** Two windows of which one contains the other are one test, not two.
- SSOIS and IRSA drop connections. Every list has a `no_answer` field: look at it before saying that nothing exists. The Legacy viewer answers HTTP 500 outside its footprint.

## Words
"Peak", "track", "linked candidate", "confirmed from the ground". Not in a list we checked does not mean new.
