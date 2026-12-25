# Job 2, step 1: other DECam nights of 2015 to 2017. Written 2026-12-25 06:06 UTC, before these images were opened

Orbit from the six positions of job 1 (images alone; chi-square 5.6 of 6). Region: errors doubled, 3 sigma, at least 1.5 arcsec. A single source must pass the rules inside it.

| Image | Middle, UTC | Band, s | RA | Dec | 1 sigma, arcsec (long x short, angle) | Region: half length x half width, arcsec | Expected mag | Expected S/N |
|---|---|---|---|---|---|---|---|---|
| c4d_150829_014247_ori-N28 | 2015-08-29T01:41:39 | r, 30 | 340.768388 | +6.323583 | 0.17 x 0.04, 28 deg | 1.5 x 1.5 | 22.2 | 10 |
| c4d_150829_014344_ori-N27 | 2015-08-29T01:42:36 | r, 30 | 340.768375 | +6.323580 | 0.17 x 0.04, 28 deg | 1.5 x 1.5 | 22.2 | 10 |
| decam-562813-N10 | 2016-08-11T05:28:43 | z, 120 | 341.865813 | +7.354861 | 0.07 x 0.03, 26 deg | 1.5 x 1.5 | 22.0 | 8 |
| decam-562820-N10 | 2016-08-11T05:43:50 | g, 175 | 341.865625 | +7.354829 | 0.07 x 0.03, 26 deg | 1.5 x 1.5 | 22.8 | 17 |
| decam-661967-N27 | 2017-07-25T06:58:48 | g, 168 | 342.922067 | +8.332489 | 0.03 x 0.03, 74 deg | 1.5 x 1.5 | 22.9 | 17 |
| decam-670328-N26 | 2017-08-22T04:01:55 | r, 46 | 342.452573 | +8.269422 | 0.06 x 0.03, 65 deg | 1.5 x 1.5 | 22.2 | 12 |

**Known before:** the reviewer of `survey-p` reported S/N 4.1 for the z image of 11 August 2016 and the second program there S/N 14.3 for 22 August 2017, on chip N27 by its name. The place lies on N26, 35 pixels from the edge, so N26 is used here. 661967-N27 is on a night that already counts; it adds a position, not a night.
**Blind list for the second program:** `second/list2.json`, 18 regions of 10 arcsec radius, 6 with the place and 12 controls. SHA-256 of the key: `eec3d6d94d07fe405a944120e77382a1b1d7bd935561ea9a8bf3c579a228a88b`. For a position to count, the source of the second program must lie in the region of the table.
**First program:** `job1.py` with the two repairs named in `JOB1.md` (central 95% to its 97.5th percentile; a neighbour must be a separate peak). They bring the code to the written rules and are made before these images are opened.
**How images were looked for:** all DECam chips of the Legacy Surveys viewer near the path (9,509 chips, 416 exposures, 2012 to 2024): ten hold P4, seven of them known before under this or the neighbouring chip. Archive lists at CADC: raw DECam frames of 2012 to 2017, of which only the two of 29 August 2015 hold P4 and are not in the viewer.
