# More years for the objects that hang on few nights

Written 25 December 2026, 00:05 UTC. Work on branch `arcs-1`, push there only. **You send nothing to anyone.**

## Why
Seven objects have been reported and published (`FINDINGS.md`). Two of them were seen in single images over two years only: **A13** (November 2015 to November 2017) and **A19** (March 2018 to February 2020). The size of A19's orbit hangs on its first and last night. `TOOLS.md` on branch `tools-1` shows that a group of nights could be moved by 10 to 20 arcsec before the night test would notice. A search of the same kind for A11 has just found the object in archives that we had hardly used. So: find both in other years. Then, in this order and if time is left: A32 (nothing before 2019), A5, A27, A2, A24.

## The work
1. **Rules first.** Push `arcs/RULES.md` before you open an image. Take the rules of `mpc/RULES.md` (branch `mpc-3`) for a position and those of `tasks/link.md` for the link. Later changes only as dated lines with a reason.
2. **Predict** each object for every year from 2000 to 2026 with its error ellipse. Start from `mpc-final/orbits.json` (branch `mpc-final`) and the TESS places. Test the prediction on two known distant objects first.
3. **Search** for single exposures that can show it at S/N 5 or more: Pan-STARRS single-epoch warps, CFHT MegaCam and other CADC holdings (through SSOIS and the CADC tables), Mayall Mosaic3, Bok and DECam images served by the Legacy Surveys, ZTF single exposures, PTF, SDSS, ESO WFI, OmegaCAM and VIRCAM, Mt Lemmon and Catalina. Highest expected S/N first. List also what exists but cannot be reached from your machine (NOIRLab's archive usually refuses it), with exposure numbers, so that somebody else can fetch it.
4. **Measure** by the rules: Gaia DR3 with proper motion, UTC middle of the exposure, nothing at the same place on two other nights, a known asteroid in the image as a check of time and place. A subagent with its own program measures every accepted image again without seeing the first result.
5. **Chance.** Count unrelated sources that vanish on other nights in control areas beside the ellipse.
6. **What changed.** Refit with and without the new positions: size and shape of the orbit with honest errors, how far each group of nights can still be moved, where the object is in April 2027 and how well that is known. If a published position or orbit turns out wrong, write `ALERT.md` at the top of your branch at once and push it.
7. A reviewer on the Fable model sees data and code, not your conclusion, and tries to break the result.

## Output on `arcs-1`
`arcs/RESULT.md`: first what it means for each object, one line each; then the table of all exposures looked at, with S/N or limit, also the empty ones. New positions in `arcs/positions.json`, same layout as `link/positions.json` on branch `link-1`. Push after each object.
Everything by **03:00 UTC on 25 December 2026**. If time runs short, say what is missing.

No astronomer has checked this work; say so. Plain words. Never "new", "first" or "confirmed discovery". No personal data, no local paths. Contact nobody, publish nothing.
