# Tracks that cross from one chip to the next

*Session X, branch `chip-gap`, 24 December 2026. Written by an AI session. No astronomer has checked it.*

## Answer
**Joining two chips works, and it found no unknown object.** In 16 boundaries (TESS camera 1, chips 3 and 4, 11.7 deg from the ecliptic, 6 to 18 pixels/day) two tracks passed the line. Both are catalogued objects: Centaur (281371) 2008 FC76 and comet C/2006 S3 (LONEOS). No track was left to follow into a second sector.

- **Test objects:** of 424 planted crossing tracks with V 20 to 21.5, the joined search found 85% and the survey's one-chip rule 26%. Half are found at V 21.62 +- 0.04. The survey's rule never reaches half.
- **The gain is all in the gap.** 74% of crossing tracks have their middle in the gap, where the survey does not look: 84% found joined, 1% with one chip. When the middle is on a chip, the two searches do equally well (88% and 86%). So the survey did not lose the other crossing tracks, as we had thought.
- **It is a small area.** The gain equals a strip about 70 pixels wide per boundary: 4.7 square degrees, or 1.7% of the two chips.
- **Cost:** about 9 minutes per boundary on 4 cores with five shuffled copies, plus about 7 minutes of download (30-minute images).

**Advice:** switch it on in a next run that has the images loaded anyway. It is not worth a campaign of its own.

## What was done
1. 512 columns on each side of the gap were cleaned with the survey's star subtraction. Asteroids were masked to V 21.5 (survey: 19) with wider radii.
2. Chip 4 was laid onto the pixel grid of chip 3 with the sky solution (WCS) of both. The gap is 118 pixels wide and has zero weight.
3. The survey's own search ran on the joined image. Searched: tracks with their middle in the gap or within 250 pixels of it. Forward (eastward) bound orbits only.
4. **Pass line, pushed before any search:** joined S/N 8 or more, 3 or more on each chip, the survey's cuts (but 3 filled time segments instead of 4), and fewer than 0.1 false tracks expected.

All rules with their times are in `PROTOCOL-GAP.md`. Each line was pushed before the real search it applies to.

## Checks before the real search
**Join.** 60 catalogued asteroids per pilot sector cross the gap. Their light lies within 0.23 pixel (median, each axis) of the catalogued path on both chips, in S22 and in S23. The rule was 0.5.

**Planted objects, S22 and S23, 800 crossing tracks** (at least 10% of the time on each chip; planted before star subtraction):

| V | planted | joined | one chip (survey's rule) |
|---|---|---|---|
| 19.5 to 20 | 114 | 96% | 18% |
| 20 to 20.5 | 154 | 92% | 25% |
| 20.5 to 21 | 132 | 86% | 28% |
| 21 to 21.5 | 138 | 76% | 25% |
| 21.5 to 22 | 135 | 42% | 12% |
| 22 to 22.5 | 127 | 2% | 2% |

By speed, V 20 to 21.5:

| pixels/day | planted | joined | one chip |
|---|---|---|---|
| 6 to 10 | 82 | 63% | 0% |
| 10 to 14 | 135 | 90% | 12% |
| 14 to 18 | 207 | 90% | 45% |

Slow objects spend most of the month in the gap, so they do worse. Below about 8 pixels/day the time-segment and per-chip conditions reject a quarter of them although the S/N is over 8.

**False alarms.** Time was cut into 8 blocks and shuffled. Motion inside a block was kept, and the search ran forward. The reversed search is shown beside it.

| Group | shuffled copies | crossing peaks at 6.5 or more per copy, sum of the group | strongest | reversed, sum | line | false tracks expected at the line |
|---|---|---|---|---|---|---|
| S22, S23 | 10 each | 4.3 | 7.54 | 5 | 8.0 | 0.019 |
| S8, S33, S3, S2, S21, S9, S10, S4, S17 | 5 each | 14.6 | 7.98 | 14 | 8.25 | 0.055 |
| S1, S18, S5, S20, S7 | 5 each | 9.6 | 8.32 | 4 | 8.5 | 0.012 |

At 8.0 the nine added boundaries would have expected 0.12, so the rule moved their line to 8.25. In the last group one shuffled peak of 8.32 moved it to 8.5. The expected numbers come from an exponential fit. The count at the line was zero in every group; by itself that only says fewer than about 0.3 (pilot) or 0.6 (each added group) at 95%. Over all 16 boundaries the fits add up to 0.09.

## Real search, once per boundary
| Sector | unknown crossing peaks at 6.5 or more | strongest of these | passed the line |
|---|---|---|---|
| S22 | 2 | 6.94 | none |
| S23 | 3 | 6.73 | none |
| S8 | 2 | 6.78 | C/2006 S3 (known), 31.7 |
| S33 | 3 | 6.83 | 2008 FC76 (known), 44.9 |
| S3 | 1 | 6.69 | none |
| S2 | 2 | 7.35 | none |
| S21 | 3 | 6.84 | none |
| S9 | 0 | - | none |
| S10 | 1 | 6.68 | none |
| S4 | 2 | 6.63 | none |
| S17 | 1 | 6.58 | none |
| S1 | 4 | 6.70 | none |
| S18 | 1 | 6.54 | none |
| S5 | 1 | 6.64 | none |
| S20 | 0 | - | none |
| S7 | 4 | 6.82 | none |

- Without the two known objects there are 30 crossing peaks at 6.5 or more; the shuffled copies predict 28.5. There is no excess.
- **2008 FC76** (V 20.3, 10.9 pixels/day): z 44.9, S/N 26.9 and 35.7 on the two chips, 0.2 pixel from the catalogued path. Its middle lies in the gap, so the survey's rule cannot find it.
- **C/2006 S3** (12.9 pixels/day): z 31.7, S/N 27.7 and 15.5, 0.6 pixel from the path on chip 3 and 0.3 on chip 4.
- Both were named as known answers, and their S/N along the catalogued path was looked at, before the search. The search itself does not use their places.
- The pilot sectors hold no catalogued crossing object bright enough to test.
- The strongest unknown peak, S2 at 7.35, is below the line. All its time on chip 4 falls in one of the eight time segments. It was not followed.
- **Strong peaks on one chip only** (cuts passed, z 7.5 or more) are not crossing tracks. There are 13 (`results/chip-gap/one_chip_peaks.json`). Twelve are in the survey's own lists within 8 pixels at S/N of about 7.5 or more, seven of them catalogued or already tied to an object. Same images, so none is a second sighting. One of the twelve is the open peak C12, S9 1-3 (1742, 287), z 8.8 here and 8.5 there.
- **For the lead:** the thirteenth is S7 1-4 (215.1, 377.5), speed (13.0, 0.3) pixels/day, z 8.9 here; the survey's lists hold only a peak of 6.6 near that place. No catalogued object lies within 8 pixels at a similar speed (MPC orbits and JPL comets as loaded today). Asteroid (420) Bertholda (V 13.0) passes 1.9 pixels from the path in the last eighth of the sector, which may add to it, but other parts carry S/N too. It is one peak in one sector, found outside the rule of this pilot, and was not followed.

## Changed on the way
- In S8, shuffling put pieces of the bright comet together and made a false crossing peak of 8.83. The two known objects were then cut out of the shuffled copies of S8 and S33 (not out of the real data), and the copies made again. This was written down before those fields' real search. The earlier results are in `results/chip-gap/before_mask/`.
- S4 and S17, then S1, S18, S5, S20 and S7, were added after the pilot's real search, each group before its images were loaded.

## Not checked
- Completeness was measured in S22 and S23 only, two fields with few stars. Crowded fields will be worse.
- The one-chip numbers come from the same images with the deeper asteroid mask, not from the survey's own files.
- Second sectors: no unknown track passed, so none was looked at.
- Tracks with less than 10% of the time on one chip, backward orbits, speeds below 6 pixels/day, boundaries between chips 1 and 2, and the other cameras.
- S35 and S36 hold one catalogued crossing comet each and were not run.
- The planted objects share the light model, orbits and sky solution with the search. The two known objects are the only outside test of the whole chain.

## Files
`gap/` (code), `results/chip-gap/` (every count, peak and picture), `PROTOCOL-GAP.md` (rules). To repeat one boundary: `python -m gap.load S 1 3 1536 2048`, `python -m gap.load S 1 4 0 512`, `python -m search.known S 1 3` and `S 1 4` with `TESS_TRACK_V=21.5`, then `python -m gap.run S 1 3 4 join rev sh1 sh2 sh3 sh4 sh5 real`.
