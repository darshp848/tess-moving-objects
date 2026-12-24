# Details added to Part 3 (tests G1 to G4)

2026-12-24 17:23 UTC, before any image of these sectors was opened. The pass lines of `safeguards/RULES.md` are not changed.

- Frames: one good frame per hour bin on each of the four CCDs (quality flags other than stray light are dropped). The peak's own CCD gets all frames, averaged per hour, only where the track crosses an output edge (A18 in S28, A8 in S2, A15 in S47).
- Peak's own flux F: the value `vet.flux` of the survey JSON, in e/s. My own flux is given beside it as a check. The 300 F line uses the JSON value.
- Path: `search/geom.py` with delta, va, vb of the JSON. The rebuilt ends must agree with the saved ends within 1 px, or the sector is "not testable".
- Bins that count: bins with a good frame in which the peak's own place is on the light-sensitive part of its CCD. Later or earlier no copy can exist. The 80% coverage rule is applied to these bins.
- G1 value per bin: 5 x 5 pixel sum on the mapped place, minus the median of the same pixels over +-24 h (this removes stars), after a smooth sky is removed. At a CCD edge the sum over the pixels that exist is divided by the share of light they hold (Gaussian, sigma 0.85 px); below a share of 0.4 the bin is not measured. Bins where the mapped place is within 6 px of the peak itself are left out.
- G1b per track: median over all bins divided by F, with its error (1.25 x robust spread / root n), and the highest running median over 24 bins divided by F.
- G2: matched filter and cleaning of `rev.py` (branch `fable-s11`), errors scaled by the spread of random parallel tracks.
- G3: sb_ident is asked at the start, middle and end of the sector, V < 13.5; positions from Horizons every hour, seen from TESS.
- Known answer: a made-up peak whose track is the copied, then the mirrored place of a real asteroid (V < 13.5) on another CCD, with F = asteroid flux / 1000. G1 and G3 must both flag it. The same track moved by 25 rows must not be flagged. If this fails, no object is judged with the code.
- Limit known beforehand: the tests assume that a copy keeps the row and the readout index. A copy with another geometry would not be seen.

2026-12-24 17:36 UTC, after A20 (both sectors) and A18 in S68 were run, before Neptune was opened.
- Extra check of the geometry that G1 and G3 assume. Han et al. name copies of Uranus and Neptune. Uranus was on camera 4 CCD 2 in Sector 42 (V 5.8), Neptune on camera 1 CCD 1 in Sector 70 (V 7.7). Each track is mapped to the 31 other places (4 outputs x 4 CCDs, copied and mirrored) and a map of the stacked flux is made within +-40 columns and +-20 rows of each (stars removed by the median of the whole sector, since the planets are slow). If a copy is found (S/N over 6 on the spread of the map) within 2 px of offset 0, the geometry is right for that pair of outputs and its strength is measured. If copies lie at other offsets, G1 and G3 looked at the wrong place and every verdict here must say so. If nothing is found, an upper limit is given. Uranus first; Neptune if time allows.
- A body that crosses the peak's row and index for hours only (17 Thetis in S29, 9 hours) is a flag of G3 by the rule and is reported as one. Beside it the peak's flux without those hours (+-12 h) is given. This second number was added after the flag was seen.

2026-12-24 17:55 UTC, after my own flux of A15 in S20 came out at half the JSON value from one frame per hour (0.13 +- 0.04 against 0.27), and at 1.8 sigma in S60.
- A15 in S20 and S60: own flux again with all frames, same path, same code. Reported whatever it gives. This is a check of the peak, not one of G1 to G4.
