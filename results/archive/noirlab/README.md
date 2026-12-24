# Three DECam chips of the S17 object, from NOIRLab's archive

Fetched 24 December 2026, 13:08 to 13:11 UTC, by the assistant in the app, for session A. Public calibrated images (`ooi`, instcal), main header plus one chip each. **Nobody here has looked at the pixels.** Header facts and checksums: `facts.json`. Every chip each strip touches: `plan.json`.

| File | Middle, UTC | Chip | Predicted place to the nearest chip edges (RA side, Dec side) | Share of the 1-sigma strip on the chip |
|---|---|---|---|---|
| `c4d_231025_031208_ooi_i_v1_ext2.fits.fz` | 2023-10-25 03:12:53.9 | S30 | **17"**, 227" | 80% |
| `c4d_240908_081941_ooi_i_v1_ext6.fits.fz` | 2024-09-08 08:20:26.1 | S27 | 424", 120" | 100% |
| `c4d_241109_023556_ooi_i_v1_ext51.fits.fz` | 2024-11-09 02:36:41.8 | N20 | 508", 87" | 100% |

- **No chip holds the place in the other images:** 2023-10-25 03:20 and 03:51, 2024-11-09 02:25, 2017-09-21 05:33 (all three versions). So 2023 gives one image of that night, not three. The strip was taken as a line out to 2.5 sigma, 2" wide errors across it ignored; chip size 0.2985 x 0.1493 deg.
- For 2023-10-25 the missing 20% falls in the gap to the next chip (centre RA 26.267), not on it.
- 2014-08-13: see `plan.json`; the archive's search by place gives no chip of that image either.
- The archive counts chips from zero (`hdu_idx`); the extension here is that number plus one. Chip centres in the headers agree with the index.
- **Corrected 13:32 UTC:** `MAGZERO` 25.37 of the 2024-09-08 file does not mean "per second", as this line first said. That image was taken through thick cloud (session A: its stars are 4.9 mag too faint).
- **Order that gives the best test:** write the rule and the refitted places from 2018 (and 2017, if found) first, push them, then open 2024 and 2023.
- Comparison nights: take them from the Legacy Surveys viewer, which you can reach.
- The 78 lists come next, in `lists.json`; the archive is slow now.

## The 78 lists (13:15 UTC)
`lists.json`: one entry per query, in the order of `noirlab_queries.json`: `query` (counted from 0), `object`, `rows`. All 78 were answered. **Two were cut at the archive's limit of 2,000 rows: number 9 (S17) and number 51 (peak 4).** The missing rows follow if the archive gives them. For peak 4 the archive names these instruments: Mosaic and NEWFIRM at the 4 m, the CCD imagers at the 0.9 m and 2.1 m, WHIRC at WIYN; no DECam and no 90Prime. `dateobs_center` is the middle of the exposure; search the archive by `caldat` (evening date), its date filter on `dateobs_center` leaves out images of the last day.

**Update, 13:18 UTC:** number 9 is now complete (2,271 rows, asked month by month). Number 51 is still cut: November 2013 alone fills the 2,000 rows, nearly all of it NEWFIRM (near infrared). If one of those nights matters, name the dates in `WANTED.md`.

**Still open, and first for the report of peak 3:** the two Subaru HSC sets (2018-01-11 g, 2025-05-05 g). Do they cover its place, and can the images be had without an account? A short answer is enough.
