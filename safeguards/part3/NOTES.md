# Part 3: copies inside the camera (tests G1 to G4 and the known answers)

Work of a Claude Opus subagent of session "safeguards", 24 December 2026. No astronomer has checked it. Nothing was sent to anyone.
Rules: `safeguards/RULES.md` (Part 3) and `RULES-ADDED.md` (written before the pixels they judge, except where it says otherwise). G5 and G6 are not here.

## Result

<!-- table -->
| object | sector | G1 | largest share of bins over 300 F | brightest moving source on a mapped track (median, in units of the peak) | G2 | G3 | G4 | not covered | verdict of these tests |
|---|---|---|---|---|---|---|---|---|---|
| A20 | 1 | pass | 3.7% | 0.24 +- 0.15 (CCD 4 D, copied) | not testable (no output edge crossed) | no flag | no flag | none | no copy found |
| A20 | 29 | pass | 3.3% | 0.49 +- 0.17 (CCD 4 D, copied) | not testable (no output edge crossed) | FLAG for hours only: 17 Thetis 9 h; flux without these hours 1.748 +- 0.077, with them 1.778 +- 0.069 | no flag | none | no copy found |
| A18 | 28 | pass | 1.7% | 1.01 +- 0.44 (CCD 3 A, copied) | pass (A 0.529 +- 0.053, S/N 10.0, B 0.633 +- 0.046, S/N 13.8) | no flag | no flag | none | no copy found |
| A18 | 68 | pass | 2.9% | 2.29 +- 0.69 (CCD 4 A, copied) | not testable (no output edge crossed) | no flag | no flag | none | no copy found |
| A8 | 2 | pass | 1.5% | 0.45 +- 0.14 (CCD 4 B, copied) | pass (C 0.87 +- 0.045, S/N 19.2, D 0.802 +- 0.048, S/N 16.6) | no flag | no flag | none | no copy found |
| A8 | 44 | pass | 0.9% | 0.62 +- 0.28 (CCD 3 D, copied) | not testable (no output edge crossed) | FLAG for hours only: 974 Lioba 12 h | no flag | none | no copy found |
| A14 | 20 | pass | 2.9% | 1.93 +- 0.57 (CCD 3 C, copied) | not testable (no output edge crossed) | FLAG for hours only: 174 Phaedra 13 h, 192 Nausikaa 20 h; flux without these hours 0.4 +- 0.051, with them 0.389 +- 0.046 | no flag | none | no copy found |
| A14 | 47 | pass | 3.6% | 1.26 +- 0.57 (CCD 2 B, copied) | not testable (no output edge crossed) | no flag | no flag | none | no copy found |
| A15 | 20 | pass | 4.4% | 2.55 +- 0.99 (CCD 3 A, copied) | not testable (no output edge crossed) | no flag | no flag | none | no copy found |
| A15 | 60 | pass | 5.2% | 3.19 +- 1.54 (CCD 3 C, mirrored) | not testable (no output edge crossed) | no flag | no flag | none | no copy found |
| A15 | 47 | not tested | | | not tested | FLAG for hours only: Moon 1 h | no flag | G1, G2 | incomplete |
<!-- end -->

"No copy found" means: with the copy geometry tested below, no brighter moving source feeds this peak. It does not mean that the peak is a real object, and it does not test the link between two sectors.
F is the peak's own flux in e/s from the survey JSON. The numbers per track are in `g12_*.json`, the bodies in `g34_*.json`.

## Known answers

- A made-up peak was put at the copied, then at the mirrored place of asteroid 196 Philomela (V 11.1, 13,400 e/s, Sector 1, CCD 3). G1 and G3 flagged both. Moved by 25 rows, neither flagged. File `plant_s1.json`.
- Two real copies as a check of the geometry (`cross.py`, `cross_*.json`, `cross.png`). Neptune, Sector 70, output D of CCD 1: copies in outputs A, B, C of the same CCD, at the same row and the same readout index within 1 px, strengths -1.1e-4, +0.7e-4, +1.4e-4 (S/N 19 to 40). CCD 2 of the same camera shows them too: 1.2e-4 in output A (S/N 32), 0.4e-4 in C, 0.3e-4 in B; so does CCD 4: 0.4e-4 in B, 0.2e-4 in C. Uranus, Sector 42 camera 4, output A of CCD 2: 1.6e-5 in B, 0.7e-5 in C (Uranus is overexposed, so these two are not true strengths). No copy was seen at a mirrored place.
- So the geometry of G1 and G3 is the real one for these two cases, and copies do pass from one CCD to another. The strongest copy seen is 1.4e-4 of its source. The 300 F line of G1 is then about 20 times stricter than needed: a copy as bright as the peak needs a source of about 7,000 F.
- The smooth glow of the planet was removed from these maps after a first look. The copies were seen before and after.

## Limits

- Only two planets, each in one output, were used to measure the copies. Other outputs, cameras and years may differ by a few times.
- Optical ghosts are tested only by G4 (reflection through the camera centre) and only for planets, asteroids and comets of V < 13.5. Bright stars were not tested. A star does not move, so its ghost would not follow the path of a distant object.
- G3 flags by the letter of its rule any body that crosses the peak's row and index, even for hours. Such a body moves tens of pixels a day in another direction and cannot make a track of weeks. The flux without those hours is given beside the flag. This second number was added after the first flag was seen.
