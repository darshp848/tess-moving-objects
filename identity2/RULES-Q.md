# Session Q, part 1: rules, written before any published list was compared

Written 15:14 UTC, 24 December 2026 (machine clock). Seen so far: the README texts of OrbitSift version 6 and of the Giorgi record, file names and sizes. No position of either list has been compared with anything. The task text itself already names one suspect, HSC0857 for A13.

**Our objects.** A2 to A13 of `results/OBJECTS.md`; every link of the table "Links without a known object, c3 below 0.01" in `LINKS.md` on `linker` that has no name there (each pair of places once; fast and slow versions of one object count as one). A1 is done elsewhere.

**Their objects.** (O) OrbitSift v6, all `anc/*.psv` positions, by name; where two files give the same exposure the later one is used. (G) Giorgi, Zenodo 25157200, measured positions in tables S4 and S5. (M) Minor Planet Center objects with a over 5.5 au and q over 4.5 au (or e of 1 or more) whose arc is given in days or whose U is 6 to 9; screened with their orbit at the first and last observing date, positions fetched for the survivors. (T) MPC isolated tracklets of all years.

**Screen.** Our orbit cloud (ground orbit where there is one, else the fit of the two TESS lines, else the range of bound orbits of the one TESS line) is carried to the first, middle and last date of each object of O, G and M. A pair is kept if at all three dates the published place lies inside the cloud widened by 0.2 deg. For ground orbits the cloud is taken as 0.2 deg around the prediction. T: inside the cloud widened by 30 arcsec, and motion within 20% or 3 arcsec/h of the prediction; this is a list of leads, not of matches.

**Joint fit.** One orbit, Sun and planets, free state of six numbers, seen from TESS and from the ground station. Data: the published positions (0.5 arcsec each) and nine places along the TESS track of each sector (6 arcsec each), the weights of session F. Positions that are off by more than 0.5 arcsec and 3 times the rms in the fit to the published positions alone are left out of both fits and counted. Starts: the nearest orbits of our cloud, and the published orbit if there is one.
- **SAME** needs all of: (1) every TESS place within 21 arcsec; (2) rms of the published positions up by less than 0.15 arcsec against the fit to them alone; (3) none of 1,000 shifted copies passes (1) and (2) with a total chi-square as low as the real one. A shifted copy moves all TESS places of the pair by one random vector, uniform in a disc of 0.5 deg radius, 63 arcsec at least; the fit is started from the real solution and from the solution to the published positions alone.
- **NOT DECIDED**: (1) and (2) pass and (3) fails, or the fit does not converge from any start (step below 1e-3 of chi-square), or fewer than 3 published positions.
- **DIFFERENT**: converged, and (1) or (2) fails.
Also reported: how many of the 1,000 copies pass (1) and (2) at all, and the number of pairs tried.

**Known answers, run before the open objects.** Session F's four matches (S7 1-3 slow (921, 1774) = 2026 ES136; S7 1-3 fast (1910, 1125) = 2026 EH139; S1 1-4 slow (308, 1154) = 2025 NA550; S10 1-4 slow (1273, 1886) = 2026 ER137) go through screen and fit. The screen must keep the right object, and the fit must say SAME. F's own record shows that for a 33 to 39 day arc a shifted copy can nearly pass, so if (3) fails for one of them the number of copies is reported and the verdict stays NOT DECIDED; thresholds are not changed.
The orbit code must agree with JPL Horizons within 0.1 arcsec for one distant object over 10 years before it is used.
