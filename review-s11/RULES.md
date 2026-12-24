# Rules for the Fable review of the "Sector 11 object" (branch fable-s11)

Each rule is written and pushed before the pixels it concerns are looked at. Times are from the machine clock (UTC).
Inputs taken from the survey JSON files only (survey-e s0011_1_4.json, survey-n s0037_1_2.json):
- S11 cam 1 CCD 4: x 973.41, y 1831.58 (trimmed columns, raw x = x + 44), v = (+13.168, +1.422) px/day, tref BTJD 1610.3393, survey z 27.0, survey distance 15.67 au.
- S37 cam 1 CCD 2: x 375.45, y 1525.48, v = (-12.219, -0.992) px/day, tref BTJD 2319.9393, survey z 23.4, survey distance 17.84 au.

## Step 1 and step 2 rules, written 2026-12-24 14:23 UTC, before any frame was opened

### Own loading and cleaning (same for both sectors, the control and the injections)
- Frames: SPOC calibrated FFIs, full-width row bands by HTTP range (`fetch.py`). Frames with DQUALITY != 0 are dropped. Averaged into 1 h bins.
- Cleaning: per bin a smooth sky level is removed (median in 32-column cells along the band, interpolated). Each pixel's time series then has a running median over +-1.0 day removed (a source moving at 12 px/day stays under 5 h on a pixel). Per-pixel noise is the robust spread (1.48 MAD) of its residuals; per-bin noise scale is the robust spread over the band. Pixels above the 97th percentile of per-pixel noise are given zero weight. This is a different cleaner from `search/` (no principal components, no splines).
- Matched filter: Gaussian of sigma 0.85 px, with the variance map. Stack S/N = sum(w m) / sqrt(sum w), divided by the spread of 2000 random parallel tracks (same velocity, shifted in x and y inside the band, target within 15 px left out). All S/N I quote are on this scale.
- Track model: x(t), y(t) = quadratic in time for each axis plus P times the TESS parallax term. The parallax term is the geocentric position of TESS (JPL Horizons, -95, 1 h steps), projected on the sky plane at the peak's sky position, divided by the survey's distance for that sector (15.67 or 17.84 au) and turned into pixels with the frame WCS. P = 1: an object at that distance. P = 0: no parallax (something fixed to the detector frame or at infinity).
- The fit maximises S/N over the six polynomial terms, starting at the survey values, for P on a grid from -2 to 8 in steps of 0.25. The error on P is where S/N squared falls by 1 from its maximum (by 9 for 3 sigma).

### 1a. Real or not, per sector. PASS needs all of:
- R1: my S/N at the best track >= 10 in S11 and >= 8 in S37 (the survey says 27 and 23; my cleaner is simpler, so I ask for less).
- R2: with the track fixed, the sector cut into four parts of equal on-chip time: every part has S/N > 3, and the fluxes of the four parts agree with one constant (chi-square probability > 0.001).
- R3: S/N at the same pixel track reversed in time about tref (x0, y0 kept, velocity sign flipped) is below 5.
- R4 parallax: best P is more than 3 sigma above 0, and P = 1 lies within 3 sigma. I also give the distance from the parallax alone (survey distance / P). FAIL as "object at the fitted distance" if P = 1 is outside 3 sigma; "no parallax" if P = 0 is inside 2 sigma.
- R5 point-like: shift-and-add image along the best track; Gaussian fit along and across the motion. Compared with ten point sources of five times the flux, injected into the raw band before cleaning on parallel tracks 25 to 60 px away, smeared over each frame. Point-like if both widths are within 3 sigma (spread of the injections plus fit error) of the injection mean. Wider by more than 3 sigma on either axis: "spread out". This is reported, it does not decide R1 to R4.
- Control: one known object of similar brightness in each field gets exactly the same treatment (S11: 2013 AZ60, listed in the survey JSON at V 21.2; S37: chosen from the JPL list before its pixels are looked at, named in the commit). The control must give P within 3 sigma of 1 at its JPL distance; otherwise my parallax test is not trusted and I say so.

### 2. Ghost tests, both sectors. 
TESS reads four outputs per CCD (A to D, 512 science columns each; A and C from the left, B and D from the right) and the four CCDs of a camera in step. A bright source makes a weak copy at the same row and the same readout index in other outputs: the same column offset ("copied") or the mirror column ("mirrored"). I take no crosstalk coefficient from memory as a fact; I assume it is below 1/300, which is far above any value I know of for TESS (order 1e-4 and less).
- G1: for every time bin the track position is turned into (row, readout index). For each of the 4 outputs of each of the 4 CCDs of camera 1, and for both orientations (copied and mirrored), the raw sky-subtracted frames (no time filter) are stacked along the mapped track, with the mapping done again whenever the peak's track changes output. That is 32 mapped tracks less the peak's own. PASS (no electronic ghost): no mapped track holds a moving source with mean flux above 300 times the peak's own flux, and no single-bin source above 300 times either along it for more than 20% of the bins. A source found there is named and its flux ratio given.
- G2: flux of the peak before and after its track crosses an output edge, each with its error. A ghost made in one output pair cannot cross unchanged. PASS: both sides have S/N > 3 and the fluxes agree within 3 sigma. If the track does not cross an edge in a sector, I say so.
- G3: list of planets and of asteroids and comets with V < 13 on camera 1 (all four CCDs, plus 3 deg around) during the sector, from JPL (Horizons, sb_ident). For each: pixel track on its CCD, the row and readout-index distance to the peak's track at the same time, and the motion vector. Flag: same row within 10 px and same readout index within 10 px (copied or mirrored) at any time.
- G4 optical: for each object of that list, its point reflection through the camera's optical centre (gnomonic plane about the point where the four CCDs meet). Flag: the reflected place within 1.0 deg of the peak at mid-sector AND reflected motion within 3 px/day of the peak's motion. Also the direct list of stars brighter than T = 4 within 1 deg of the reflected place of the peak is NOT done unless time allows; I say so.
- Verdict of step 2: "ghost" if G1 or G3 flags a source bright enough, or G2 fails; "no ghost found" otherwise, with what was not covered.

### Amendment 1, 2026-12-24 14:27 UTC: cleaner changed, and why
Seen so far: only S11, first cleaner. Null tracks scattered 5.8 times more than the noise model (pixel residuals correlated 0.5 between neighbours, single values up to 800 sigma), and 306 of 1248 frames (25%, one stretch of 2.8 days) were dropped because they carry the stray-light flags. The peak showed at z 3.3 only. A cleaner that bad cannot test anything, so before any further look:
- Frames with only the stray-light flags (2048, 4096) are kept, as the survey does; their higher noise is weighted down by the per-bin noise. Every S/N is also given without those bins.
- Sky: medians in 32 x 32 px cells, interpolated in both directions.
- After the +-1 day running median: values beyond 5 sigma and their 8 neighbours get zero weight; a Gaussian-smoothed (sigma 4 px) copy of the remaining residual is removed from each bin; noise scales and the 5 sigma mask are made again.
- Start of the fit: curvature from the survey's own track ends (S11 a = (-0.022, -0.054) px/day^2 about v = (13.02, 1.45); S37 from its ends in the same way once the frame times are known, tried next to zero curvature), then free.
Pass lines R1 to R5 and G1 to G4 are unchanged. If the null spread stays above 1.5 I say so; z is always divided by it.
