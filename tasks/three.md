# A33, A34 and A35: known to others? More years?

Written 25 December 2026. Work on branch `three-1`, push there only. **You send nothing to anyone.** Nothing about these three objects has been reported or published so far.

Session `open-1` found three objects in the leftover signals: A33 (`open/C17.md`), A34 (`open/C73.md`) and A35 (`open/C76.md`) on branch `open-1`; places in `open/positions.json`. Its rules and doubts stand there. Two things are missing before anybody can think about a report.

## Job 1, first: strict check against known objects
Do for these three what `identity/RULES.md` and `identity/RESULT.md` on branch `identity-3` did for the ten others, with the same programs, limits and lists, read again today where they change daily: the Minor Planet Center's orbit files, isolated tracklets, positions of unnumbered objects and comets, the newest circulars and confirmation pages; JPL; OrbitSift (arXiv 2611.14330, newest version); Giorgi (Zenodo 25157200, newest version); the public SkyDex repository as it is now. Compare **positions at the dates of the others**, not only orbits. A33 and A34 have short arcs: give the size of the error region at each date, and say where the check is weak. For A34 also compare with comets that are lost or badly known, and with objects like comets of Jupiter's family.
Known answers and planted positions as in `identity-3`. Push this part as soon as it is done.

## Job 2: more years, more nights
With the way of working of branch `arcs-1` (`arcs/RULES.md`; its list of archives and its programs), look for single images that hold A33, A34 and A35 on other nights, above all in **other years**: A33 before October 2018 and after March 2019, A34 before January 2021 and after February 2021. DECam (Legacy Surveys viewer, Data Lab), CFHT (CADC), Pan-STARRS DR2 warps (header times are TAI at the start: UTC = TAI - 34 or 35 s), ZTF, SDSS, SkyMapper. For each image: write and push the predicted place, its error and the rule **before** you open it. Grow the arc step by step: nearest dates first, then a new fit, then the next.
If single images are too shallow, a sum along the one uncertain direction is a second way (see `a14-blind/RULES.md` on branch `a14-blind` for a fair way to do it, with decoys and planted objects). A sum supports an orbit; it gives no position to report.

## Job 3: which positions could be reported?
Use the pass rules of `tasks/mpc-final.md` (at least 5 positions on at least 4 nights, over a year or more; both orbit programs; no flag) and say for each of the three objects what it has and what it lacks. List the positions that two programs measured separately and that agree within 0.15 arcsec per axis and 3 combined errors. A faint coma: compare the shape of A33 and A34 in the best images with stars of the same brightness, and give a number or a limit.

## Output
`three/RESULT.md`: per object one line with "known" or "not in the lists named" or "not decided", the new arc, and "ready for a last check" or what is missing. Then tables. `three/positions.json`, `three/orbits.json` (layout of `mpc-final/orbits.json`). A reviewer on the Fable model gets data and code, not your conclusion. If one of the three is a known object, push `ALERT.md` at once.
No astronomer has checked this work; say so. Plain words, no personal data, no local paths. Contact nobody, publish nothing.
