# SURVEY-B: survey worker B, 24 December 2026

## Answer first
- {{NFIELDS}} CCD-sectors searched forward and reversed at 6 to 18 and 1 to 6 px/day, {{AREA}} square degrees counted per sector (second epochs look at partly the same sky). Claimed but not finished: {{NOTDONE}} (a second-epoch run outside `FIELDS.csv`; slow asteroids filled the list and the last step did not end, see `s0003_1_2_1000_1441_tess2.md`). Part B has no fields left.
- Peaks at z 7.5 or more that match known objects: {{NKNOWN}} (objects seen in two sectors or both ranges count each time). The search was not told where they are.
- **Three objects with no match in the lists checked were then seen in ZTF images that had not been used to fit their orbits:** S17 1-3 (956, 1607), S17 1-4 (1315, 548), S3 1-2 (1001, 1442). The orbit of the first also hits the lead's blind peak in Sector 43 within 1 px. The lead lists it as confirmed.
- **Two sources look like active comets:** S2 1-3 (1545, 1356), followed up by the lead, and S35 1-1 (1835, 673). ZTF stacks of the same weeks show spread-out light at the same moving place. For the first, the lead reports that later tests partly failed (CFHT 2019, ZTF 2019).
- **MIT Candidate-5 was very probably found again**, blind, in Sectors 2 and 29, at 37.14 +- 0.25 au (published 37.1 au). Its orbit was not known here.
- "No match" means not in the lists named in each record. It does not mean nobody has found them. This session sent nothing to anyone.

## Counts after cuts
{{COUNTS}}

The reversed counts measure noise and star residue. They do not measure real asteroids crossing a track, which add to the forward side only. Of the forward peaks at 7.5 or more that match no known object, {{NART}} were judged artefacts from their pictures, and {{NOPEN}} are listed below.

## Fields
Depth is the S/N along the true track of sources planted at V = 20.5, in five speed bins, slow to fast. Planted sources go into the averaged, sky-subtracted images, not the raw frames. Minutes are computing time.

{{FIELDS}}

Pipeline commit `35ee0c5` for S23 1-3 to S9 1-3, `0af6b87` for all others. S37 1-1 is from part C (last free field), S29 1-1 was moved forward to test a prediction, The check field S19 1-2 gave the lead's numbers exactly.

## Completeness
Not measured here with blind injections. The lead's figures (`PROTOCOL.md`, `STATUS.md`) apply: half of the planted objects found at V 22.0 to 22.15 (fast) and 21.6 to 21.8 (slow). An outside measure from these fields is how many known objects beyond 4.5 au, on the chip for most of the sector, were found at z 7.5 or more:

{{KNOWN}}

Catalog magnitudes can be wrong by 0.3 mag or more. Asteroids at 1.2 to 1.6 au that happen to move slowly were mostly missed: their paths curve too strongly for the orbits searched.

## Objects and links
| Object | State | Record in `results/followup/` |
|---|---|---|
| S17 1-3 slow (956, 1607), z 8.6 | Passed a ZTF rule written beforehand (S/N 7.3). New ZTF images only: S/N 8.9, 7.7, 7.8 against at most 4.2, 3.3, 3.7 at 300 shifted places. 23.5 au, i 38.8, e 0.37, q 21.1. Sector 43 match | `s0017_1_3_955_1606.md` |
| S17 1-4 fast (1315, 548), z 8.7 | ZTF S/N 17.6, new images 9.3 and 6.5 against at most 6.0 and 3.4. Orbit holds for 85 days: about 5.1 au, i 7.5, e 0.8 to 0.9. **Not seen 46 to 68 days earlier, fainter than expected.** Exact elements not settled | `s0017_1_4_1315_548.md` |
| S3 1-2 fast (1001, 1442), z 10.4 | First ZTF test too shallow. New images 10.0 and 7.9 against at most 5.0 and 3.8. 16.7 au, i 44.9, e 0.67. The known-object desk had a weak path match with GCT0085; the lead lists no match on file for this orbit (A22). **No second TESS sector:** Sector 43 (2-4) shows no match, but only S/N 5 was expected there | `s0003_1_2_1000_1441.md`, `..._tess2.md` |
| S2 1-1 slow (430, 932) with S29 1-1 (539, 989) | One orbit at 37.1 au, box written before Sector 29 was loaded, 0.016 chance links expected. Very probably MIT Candidate-5 | `s0002_1_1_candidate5.md` |
| S2 1-1 slow (583, 792) with S29 1-1 (963, 654) | One orbit at 31.3 au, 0.026 chance links expected. The second peak is only z 6.7. Linked candidate | same |
| S2 1-3 fast (1545, 1356), z 28.7 | Real motion with TESS parallax; spread out in ZTF. With the lead | `results/part-b/s0002_1_3_peak_x1545.md` |
| S35 1-1 fast (1835, 673), z 35 | Stretched in TESS, spread out in ZTF (exploratory look, S/N 6.8). About 18 au from one sector. The point-source rule was not passed | `s0035_1_1_1835_672.md` |
| S29 1-1 fast (875, -1), z 30, with worker M's S1 1-2 (90, 635), z 33 | One orbit, 12.2 au in 2018, i 27.8; 1 in 250 by chance. **But:** my box for Sector 1 was missed, DECam had no image, and in Sector 97 (2025) it is not there at the expected brightness (S/N 5.5 at a quarter of it: neither pass nor fail). Linked, not confirmed | `s0029_1_1_875_edge.md` |

## Peaks at z 7.5 or more with no match
Sorted by z. RA and Dec are the places seen from TESS at mid-sector.

{{PEAKS}}

Peaks judged artefacts, with the reason, are in `tools/b/notes.csv`.

## Problems
- 13:16 to 13:25 UTC: two copies of my driver ran at once and one took S30 1-3, which worker C had. I stopped it and withdrew the claim. S35 1-4 ran beside it and finished.
- 11:39 UTC: a merge left conflict marks in two tools for a few minutes. Fixed.
- My first note on S17 1-4 called its orbit wrong. That was too strong and is corrected in the record.
- The first Sector 97 test was blind. Injections showed it, and it was done again.
- `astroarchive.noirlab.edu` resets connections. IRSA and the Legacy Surveys viewer dropped requests at times. The CADC list misses many ZTF images, so I changed to IRSA's list at 12:05 UTC. The batch test of the ZTF stack was made with the CADC list and before the positions were taken from Palomar.
- S42 3-3, announced as a further test, was not run.
- Some ZTF looks were exploratory, without a rule beforehand: the pictures of S2 1-3 and S35 1-1. The records say so.

## Not checked
- **Lists of recent reports:** my copy of worker D's tool lacks them. The known-object desk covers most peaks up to its last run; the later fields may not be in it.
- South of declination about -28 deg ZTF has no images. The two strong S28 1-3 peaks (z 14.9 and 12.2) and the two S37 1-1 peaks (z 10.1) have had no test beyond TESS.
- No second look by another code at the peaks of the table, except S2 1-3.
- Orbits from `arc.py` are two-body and their errors are formal. Heliocentric, osculating near mid-sector.
- ZTF magnitudes assume rough colors.

## Tools left behind
`tools/b/README.md`: archive lookup, ZTF stack along a TESS track with injections (`peak_check.py`), longer arcs with a test on unused images (`arc.py`), a single strip of raw frames for a third sector (`strip.py`, `link_strip.py`). All scripts, rules, logs and tables are on this branch.
