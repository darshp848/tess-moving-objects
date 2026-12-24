# Advice for the lead: techniques to change or test (24 December 2026, 08:30 UTC)

The owner asked for this: keep checking whether other techniques would do better, and ask Fable for advice. A Fable adviser read the code at commit d46a045. This is its advice, sorted by what was checked afterwards. **Read it before you fix the field list and the protocol.** You decide; write in `STATUS.md` what you took and what you did not, with the reason.

Verdict: the core method is sound (time model per pixel, PRF matched filter, weighted stack along real orbits seen from TESS, reversed null, injections before cleaning). Do not replace it. The weak points are below.

## Checked in the code: fix these
| Where | Problem | Suggested change |
|---|---|---|
| `search/stack.py`, `run(top=12)` | Only 12 grid peaks per tile are refined. One bright mover, its side peaks, or the injections themselves can fill them, so a faint object is lost before it is scored. | Refine 100 or more, cluster them, mask the track of anything bright, search the tile again. Compare recovery at V 21 to 21.5 with 12, 50 and 200. |
| `search/load.py:95` | `365*(year-2018)` gives 31 December 2020 and 1 January 2021 the same day number. Sectors 1 to 26 are safe, Sector 33 is not. | Use real dates before any sector past 26. |
| `search/fields.py`, `score()` | Fields near the Milky Way or north of +30 deg get 1.5 to 2.5 times the score. `LITERATURE.md` sections 2 and 5 found no shortage of known Centaurs there, and those fields are crowded. | Drop the bonus, or justify it with the measured depth. |

## From the adviser's calculation, not checked: test before you rely on it
- The grid stage keeps about 70 to 82% of the ideal S/N, because positions are rounded twice and the speed step is 0.13 px/day. A single rounding would keep 92 to 95%. Refinement only recovers this for peaks that pass the cut on the number of peaks.
- `z0` (whole-pixel sums) reads 9 to 17% high against `z` (interpolated sums). Set thresholds on `z` only.
- Injections use the same PRF and the same orbit limits as the search, so completeness cannot show an error in either. Inject some with a different PRF width and some outside the orbit limits.

## Techniques worth adding
1. **Real objects as the blind test.** `FIELDS_ALL.csv` lists 114 appearances of known far objects in 94 of 416 fields. Put some of those fields early. They give completeness on real sky, which nobody has published at 6 to 18 px/day.
2. **Negative-flux null.** Keep the minimum of the stack as well as the maximum. It costs little and gives a second false-alarm count. It does not replace the reversed tracks: evidence rule 3 stays.
3. **Minor Planet Center Isolated Tracklet File.** Match peaks a little below the threshold with unlinked ground observations from the same month. If the chance rate, measured with reversed peaks, is low enough, this is confirmation from separate data and allows a lower threshold (6.3 instead of 7.5 is worth 0.19 mag). The limit must be in `PROTOCOL.md` before it is used. The methods session builds this tool.
4. **Two-part completeness.** Expected S/N against V on two strips per field, plus one efficiency curve from full blind injections. Check it against the full V50 on the two G2 CCDs.
5. **Ecliptic Sectors 42 to 46.** Perhaps twice as many Centaurs per CCD, but scattered light, 63 GB per CCD-sector, and slow main-belt asteroids far from opposition. Use only if a depth test on one CCD is within 0.4 mag of Sector 19.

## Suggested to drop
- The 1 to 6 px/day search on survey fields. Keep it for the gate objects. Candidate-5 and Candidate-6 are fainter than MIT's 50% depth, so a miss would mean nothing.
- Split-half or segment tests as confirmation. A chance peak passes them as easily as a real source. They only remove artefacts.

## From now on
A separate session tests techniques on branch `methods` and keeps `METHODS.md` there. Read `git show origin/methods:METHODS.md` at every gate and about once an hour. Take a change only if it does better on known objects or injections, with the reversed-track counts beside it.
