## 1. Numerical audit

I ran independent calculations in memory, including an 11-position orbital refit using a locally cached DE440s ephemeris. Nothing was changed, submitted or searched online.

| Claim | My result | Assessment |
|---|---:|---|
| Distance 42 au | 42.181795 au | Correct at orbital epoch |
| a = 45.69 au | 45.686915 au | Correct |
| e = 0.164 | 0.1636162 | Correct |
| i = 27.9° | 27.877842° | Correct |
| V ≈ 22.7 | 22.76, 22.74 | Reasonable estimate |
| H ≈ 6.5 | 6.51, 6.50 | Without phase correction |
| Positions | 11 | Correct |
| Nights | 8 | Correct |
| Dates | 2017-03-16 to 2024-04-01 | Correct |
| Seven years | 2,572.886 days | Correct |
| Single-position nights | 5 | Correct |
| RMS per axis | 0.06025″ pooled | Correct with qualification |
| Largest residual | 0.17427″, row 2 | Correct |
| 2024 prediction | 0.06061″ | Within 0.1″ |
| Older nights | 6, 2004–2014 | Correct |
| Within 0.6″ | Maximum 0.540″ | Correct |
| Asteroid controls | 10 pass, 1 inconclusive | Correct |
| Code agreement | Maximum 0.02842″ | Correct |

**Independent orbital check:** My refit gives RMS 0.06018″ and maximum 0.17395″. The six older radial offsets, chronologically, are approximately 0.540″, 0.308″, 0.151″, 0.116″, 0.142″ and 0.129″. I used approximate ground-station coordinates and Earth rotation.

The separate RMS values are 0.07809″ east and 0.03410″ north.

V is inferred from the two nearly simultaneous PS1 g/r pairs. With an illustrative H–G phase correction using G = 0.15, I obtain H ≈ 6.38–6.39. Neither V nor H is directly measured.

## 2. Every PSV row

I compared all requested fields individually against the JSON.

| Rows | UTC, RA, Dec | Both uncertainties | Mag, rmsMag, band, exposure |
|---|---|---|---|
| 1–11 inclusive | All match | All match | All match |

The largest UTC versus independently converted MJD discrepancy is 0.593 milliseconds. All exposure identifiers, proposal numbers and exposure numbers match.

**Timing caveat:** The supplied times use DATE-OBS + EXPTIME/2. Shutter opening differs from DATE-OBS by −1.31 to +1.01 seconds. The alternative midpoint in `shutter.json` is consistently 0.52–0.53 seconds later. This is negligible for the reported astrometry but worth documenting.

## 3. ADES review

- Version, context headers, delimiters, coordinate precision, UTC formatting, `CCD`, `W84`, blank `permID` and column names look sensible.
- `rmsRA` correctly includes cos(Dec). Do not apply it again.
- `trkSub` is seven characters, within the familiar eight-character limit.
- All eleven `obsSubID` values are unique, 17 characters long. Remarks are 24–25 characters and contain no delimiters.
- `Gaia3`, `Pg`, `Pr`, `Pi`, `Pz` and `PS1_DR2` are consistent with the intended calibration. **I cannot certify** the exact accepted catalog strings, band-code rules, identifier character restrictions, `exp` acceptance or required observer metadata against the current submission schema. Validate those before submission. The original observers are available in the JSON but omitted from the header.

## 4. Recommended wording changes

**Prediction chronology:** The files establish a leave-one-night-out prediction. They do not establish that it preceded measurement.

> Fitting the other ten positions predicts the 2024 position within 0.061 arcsec.

**Residuals:**

> The combined RMS over 22 coordinate residuals is 0.060 arcsec. The largest two-dimensional residual is 0.174 arcsec.

**Asteroid control:**

> Known asteroids on other chips of the same exposures passed our checks in ten images. The first June 2021 exposure was inconclusive, with an estimated timing offset of +10.8 ± 6.7 seconds.

**Photometry:**

> The estimated V magnitude is about 22.7, giving an approximate absolute magnitude of 6.4–6.5.

**Other concerns:**

- Remove the categorical absence-on-other-nights claim unless supporting results are available for every position.
- The TESS discovery history, sector numbers and December 24 catalog searches cannot be independently verified from these files.
- Specify that the elements are heliocentric at JD 2458941.25 TDB.
- Use “I submitted” only after receiving the actual submission ID.

**Verdict — Send after the listed changes.** The astrometry and orbital linkage withstand independent numerical checks, but several statements overstate the documented evidence and ADES acceptance remains unverified.