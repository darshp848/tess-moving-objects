# The 64 open signals

Written 25 December 2026, 00:05 UTC. Work on branch `open-1`, push there only. **You send nothing to anyone.**

## Why
The survey of 130 TESS fields left 64 peaks of z 8 or more that were seen in one sector only (`results/OBJECTS.csv` and `OBJECTS.md`, branch `lead`, group C). Most got no more than a first look. Real objects of this survey were found among just such peaks. Your job: for each of the 64 either find it again, or show that it is false, or say why nobody can tell.

## The work
1. **Rules first.** Push `open/RULES.md` before you open an image. Start from `FOLLOWUP.md` (branch `lead`), `mpc/RULES.md` (branch `mpc-1`) and the reasons for rejection in group D of `OBJECTS.md`. Write down: what makes a peak false, what counts as seen again, how many looks you allow yourself, and how many false matches you expect in all.
2. **Known objects.** Check all 64 against today's lists (MPCORB, isolated tracklets, JPL, the public SkyDex lists, arXiv 2611.14330v6). Credit goes to those who listed an object.
3. **Sort.** Cheap tests first: does the peak live in both halves of the sector, does it sit on a bad column, a bright star or a scattered-light edge, how high are the reversed-motion peaks of the same field. Write the order in which you will follow the rest, and why, before you look at any outside image.
4. **Look where the error is small.** One sector gives a loose orbit, so its place is known well only for weeks around the sector, and for months along a narrow band. So look first at images taken **within about 60 days of the sector**: DECam, CFHT MegaCam, Pan-STARRS warps, Mosaic3, ZTF single images and sums, Mt Lemmon. Then a second TESS sector. Then, with the better orbit, other years.
5. **Seen again** means: single images of at least two nights at S/N 5 or more, or one such night and a second TESS sector at a place written down before, all on one orbit with the first sector, nothing at the same places on other nights, and a chance of less than 1 in 100 for the whole search of that signal, counted on shifted copies of the track.
6. A subagent with its own program repeats every success. A reviewer on the Fable model tries to break it. Test your whole chain first on two known objects of similar brightness and on ten empty places.

## Output on `open-1`
`open/RESULT.md`: how many of the 64 are now seen again, false, known to others, or still open. Then one line per signal with the reason. Details of every success in `open/<signal>.md` with positions in the layout of `link/positions.json` (branch `link-1`). Successes get the names A33, A34 and so on. Push at least every 45 minutes. A result of "none" is a full result.
Everything by **05:00 UTC on 25 December 2026**. If time runs short, say what is missing.

No astronomer has checked this work; say so. Plain words. Never "new", "first" or "discovery". No personal data, no local paths. Contact nobody, publish nothing.

Added 00:12 UTC: take slow signals and those under 14 pixels a day first. Above 14 pixels a day shuffled images give about 1.2 false signals per field (REPORT.md, branch lead), so many of those will be false.
