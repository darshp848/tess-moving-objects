# Job 2, step 2: images of 2000 and 2001. Written 2026-12-25 06:14 UTC, before these images were opened

Orbit from the eight positions of job 1 and step 1: chi-square 7.0 of 10. Region: 3 sigma with errors doubled, at least 1.5 arcsec.

| Image | Middle, UTC | Band, s | RA | Dec | 1 sigma, arcsec (long x short, angle) | Region: half length x half width, arcsec | Expected mag | Expected S/N |
|---|---|---|---|---|---|---|---|---|
| cfht-602494 | 2001-09-11T09:33:26 | R, 80 | 329.366534 | -7.577979 | 3.02 x 0.19, 39 deg | 18.1 x 1.5 | 21.9 | 23 |
| cfht-602495 | 2001-09-11T09:36:44 | B, 120 | 329.366491 | -7.577991 | 3.02 x 0.19, 39 deg | 18.1 x 1.5 | 23.3 | 9 |
| sdss-2576-5-52-r | 2001-09-19T06:01:31 | r, 54 | 329.227748 | -7.619594 | 3.01 x 0.19, 39 deg | 18.1 x 1.5 | 22.1 | 8 |
| sdss-2576-5-52-i | 2001-09-19T06:02:43 | i, 54 | 329.227734 | -7.619598 | 3.01 x 0.19, 39 deg | 18.1 x 1.5 | 22.0 | 6 |
| sdss-2576-5-52-g | 2001-09-19T06:06:18 | g, 54 | 329.227691 | -7.619611 | 3.01 x 0.19, 39 deg | 18.1 x 1.5 | 22.7 | 7 |
| sdss-1659-2-158-r | 2000-09-03T05:49:39 | r, 54 | 328.686018 | -8.542917 | 3.34 x 0.20, 39 deg | 20.1 x 1.5 | 22.1 | 9 |
| sdss-1659-2-158-i | 2000-09-03T05:50:50 | i, 54 | 328.686001 | -8.542921 | 3.34 x 0.20, 39 deg | 20.1 x 1.5 | 22.0 | 6 |
| sdss-1659-2-158-g | 2000-09-03T05:54:25 | g, 54 | 328.685953 | -8.542935 | 3.34 x 0.20, 39 deg | 20.1 x 1.5 | 22.7 | 7 |

- **CFHT 12K** (2001-09-11, program 01BC29, M. Hudson: galaxy clusters, field Abell 2399 N): only the headers were read. P4 lies at pixel (1408, 1385) of chip03, far from the edges. The two images of the southern field (602496, 602497) do not hold it.
- **SDSS** (2001-09-19 run 2576; 2000-09-03 run 1659): frames of the final release. Times: TAI of the header, 32 s off to UTC, plus the row, minus half of 53.9 s. It is not certain which moment the header means; at most 54 s, 0.04 arcsec for P4.
- **Listed, not opened:** SDSS 2008-10-30 (run 7778, camcol 6, field 145): P4 at column 2041 of 2048, the fit box is not on the frame. SDSS 2000-09-27: off the frame (column 2119). CFHT MegaCam 28 August 2008: 63 arcsec outside the camera. VIMOS 13 July 2008: outside. DECam 2012-10-03, 2014-08-15, 7 November 2017: not on a chip by the headers. Pan-STARRS warps, 129 exposures of 2009 to 2014: expected S/N 2 to 3.5 each.

**A source passes** if it lies in the region, passes the rules of `RULES.md` 1 to 8, and has the expected magnitude within 1.0; exactly one source must do so. At most 1 of 100 moved regions on the same chip may hold such a source; if more, two nights on one orbit are needed (`three/RULES.md`).
**Order:** CFHT first; then a new fit and a new, smaller region for SDSS, pushed before the first program opens an SDSS frame.
**Blind list:** `second/list3.json`, 24 regions of 25 arcsec radius, 8 with the place and 16 controls. SHA-256 of the key: `020c911c2ab3d8951ee3f3e45b88a4912020e5aff13e2a4e50935fd664f52ed9`.

**Added 06:16 UTC, before any source in the region was read:** on the CFHT chip a plane tie leaves the Gaia stars with a scatter of 0.33 arcsec in one axis (lens distortion; 95 stars). The first program therefore uses a third-order tie for this camera. Chosen from the stars alone.

## Step 2b, written 06:21 UTC, before the first program opened an SDSS frame

With the R image of 11 September 2001, which both programs accept (B is accepted by the second only; the first finds it 1.6 mag brighter than expected in B, over the limit of 1.0): Orbit: 9 positions, 2001-09-11 to 2024-08-26; chi-square 7.1 of 12, a 41.346, e 0.0895, i 31.062

| Image | Middle, UTC | Band, s | RA | Dec | 1 sigma, arcsec (long x short, angle) | Region: half length x half width, arcsec | Expected mag | Expected S/N |
|---|---|---|---|---|---|---|---|---|
| sdss-2576-5-52-r | 2001-09-19T06:01:31 | r, 54 | 329.227610 | -7.619789 | 0.03 x 0.02, 69 deg | 1.5 x 1.5 | 22.1 | 8 |
| sdss-2576-5-52-i | 2001-09-19T06:02:43 | i, 54 | 329.227595 | -7.619793 | 0.03 x 0.02, 69 deg | 1.5 x 1.5 | 22.0 | 6 |
| sdss-2576-5-52-g | 2001-09-19T06:06:18 | g, 54 | 329.227552 | -7.619806 | 0.03 x 0.02, 69 deg | 1.5 x 1.5 | 22.7 | 7 |
| sdss-1659-2-158-r | 2000-09-03T05:49:39 | r, 54 | 328.685863 | -8.543134 | 0.03 x 0.03, 36 deg | 1.5 x 1.5 | 22.1 | 9 |
| sdss-1659-2-158-i | 2000-09-03T05:50:50 | i, 54 | 328.685846 | -8.543138 | 0.03 x 0.03, 36 deg | 1.5 x 1.5 | 22.0 | 6 |
| sdss-1659-2-158-g | 2000-09-03T05:54:25 | g, 54 | 328.685798 | -8.543151 | 0.03 x 0.03, 36 deg | 1.5 x 1.5 | 22.7 | 7 |
