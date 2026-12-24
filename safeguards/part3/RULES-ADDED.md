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
