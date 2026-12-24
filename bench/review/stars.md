# Review of the star removal comparison

24 December 2026, 23:14 to 23:31 UTC. By an AI session that did not build the comparison. No astronomer has checked it. Nothing was sent.
Read: `bench/stars/`, the residuals in `/opt/b/stars` (not changed), the TESSreduce source. My tests: `/opt/b/review/s/v.py`, `v2.py`.
All tests are on the ordinary field, s0010_1_4: 16 blocks, 59 planted objects. For the crowded field, s0013_1_3, I only read a first table (`run/s13/res1.json`: ours, tglc, tglc+ours; 51 planted objects); TESSreduce was still running there.

**In short:** the order holds (tglc in the crowded field: 0.28). Ours gives about twice or more the S/N of TESSreduce and TGLC for slow objects, also with a plain weighting and with a high-pass filter along time put behind them. But neither program is made for this, so the result says "not suited alone", not "worse at star removal".

## Tests of the order
Median of each object's S/N over that of ours, 54 objects that ours sees at S/N 4 or more:

| Behind the program | tglc | tessreduce |
|---|---|---|
| as in the README | 0.42 | 0.42 |
| plain inverse variance, no clipping, no floors, no rule for slow pixels (ours with the same) | 0.38 | 0.35 |
| splines of 9 days per pixel (our own first step) | 0.40 | 0.50 |
| splines of 4.5 days | 0.40 | 0.51 |
| splines of 2.5 days | 0.43 | 0.50 |

- **The shared weighting does not favour ours.** With the plain one, ours changes little (median S/N 17.8 to 17.1), and the outside programs get worse. The README's doubt on this point can be replaced by this test.
- **Slow trends in single pixels are not the whole story.** Taking them off lifts TESSreduce to 0.5 and leaves TGLC where it was. What is missing is the other part of our cleaning: the 16 patterns that many pixels share. The README sentence that they "leave slow changes" should say so.

## Findings, most serious first

**1. "tglc+ours is better than ours" is real in the ordinary field, but it does not meet the rules so far.**
- Ratio 1.10. I drew whole 128 px blocks instead of single objects: 1.06 to 1.15. With a wider range for the choice among three combinations: 1.04 to 1.16. It is better for 46 of 54 objects, and for the 36 brightest (1.09; 1.06 to 1.17). With the light of the planted object alone (S/N with it minus without), it is 1.11. So it is not luck or selection.
- By the ratio the rules name (ratio of the medians) it is 1.07 (1.03 to 1.27). That is over the 5% margin, with the range above 1.
- `scene+ours`: 1.04 (1.01 to 1.07) is under the margin. `tessreduce+ours`: 1.02 (0.97 to 1.05), no difference shown.
- **Crowded field, first table: not confirmed.** The ratio of the medians, which the rules use, is 0.93 (0.80 to 1.29). The median of single ratios is 1.07 (1.00 to 1.11; 29 objects, 19 of them better). The rules ask that the other field is not more than 5% lower. By their own number this fails, though the range is wide.
- Choose which ratio decides before the last table is read: the rules name the first. The combinations were added later and are marked as extra tests. So call it "a candidate, to be tested on a field not used here". The gain is about 0.1 mag in depth.

**2. "Light left 0.44" for ours is right as a median, but hides a strong change with speed.**
- I got it a second way, from the weighted sum along the true track that the search uses: 0.39. The two weigh pixels differently.
- By speed: 0.35 at 1 to 2.5 px a day, 0.56 at 2.5 to 4, 0.65 at 4 to 6. It does not depend on brightness from V 20 to 22, so it is no effect of clipping.
- Any flux or magnitude taken from our cleaned images needs this correction by speed. The README text gives "two thirds lost" for slow ones; put the three numbers into the table.

**3. One of the four TESSreduce tiles has a bad alignment.**
- In tile y 1280, x 256 the shift in y jumps to -0.5 and then -0.64 px in the last 3.6 days (30 of 186 bins). The other three tiles stay within 0.1 px. That is no motion of the telescope.
- It does not carry the result: without that tile the ratio of the medians is 0.37, against 0.34 with it. State it, and give both.

**4. `tglc_detrend` uses a window that is wrong for this purpose.**
- One day is TGLC's choice for light curves of stars. A slow object stays about a day on a pixel, so the filter removes it: 17% of the light is left, and 10% for the slowest.
- With splines of 2.5 to 9 days 35 to 57% is left, but the S/N is no better (table above). So the choice does not change the order. Say that the row shows a use the program was not made for.

**5. The input is not what either program expects. Not tested by anyone.**
- They got 3 h means with the sky taken off in cells of 32 px, plus one reference frame. TESSreduce's own background steps and time windows are counted in images: its window of 501 is longer than the 186 bins here, and was meant for much shorter exposures. TGLC fits each image by itself, so it should matter less there.
- I cannot say which way this goes. One tile at the original cadence would settle it. Until then write "on our binned input".

**6. Options left out.** TESSreduce's `kernel_match`, `corr_correction` and the other two alignment methods were not tried; the README says so. `corr_correction` aims at noise that pixels share, which is just what is missing. It is the one most worth a run.

## What holds up
- **S/N scaled by random tracks.** 400 moves of the same track, the same for all methods, with a robust spread. The S/N of the true tracks without the planted objects scatters by 0.8 to 1.2, as it should.
- **Faster solver for TGLC.** Same equations; the stated difference of 0.0001 e/s in the fits compared is far under the noise of 0.5 e/s.
- **Same fakes, tracks, filter and star shape for all.** The noise-free ratios agree with the full ones within 0.03, so chance noise under the objects does not drive the table.
- **Known objects** agree with the order: 2015 BL518 has S/N 7.6 with ours, 2.4 and 3.0 with the outside programs. The other two are seen by none.

## Not checked
The faster inner steps for TESSreduce (`fast_inpaint.py`); my variants on the crowded field; raw cadence; `tessreduce_orbitref` with other weights (its files had been removed).
