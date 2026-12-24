---
parent: gaia-dr4-1627721240008525184-dark-companion
id: scan-angle-test
title: 'Scan-angle test for a blended pair: the orbit still wins, by 92.7 in BIC'
kind: follow-up
author: D. Patel (@darshp848), with Claude (Anthropic)
date: '2026-12-24'
summary: The orbit beats acceleration plus jerk plus scan-angle terms by 92.7 in BIC. 2 of 900 simulated blended pairs did as well with a good fit. This makes a blend less likely. It does not show that the companion is dark.
repo: https://github.com/darshp848/tess-moving-objects/blob/515f9f66f085f225592c76f3637767eded49b141/DARK-CHECK.md
plot:
  mode: scatter
  x_label: Orbit better by (BIC difference)
  y_label: Simulated cases that reach it (%)
  x_log: true
  highlight_x: 92.7
  series:
  - label: Simulated dark companions (100)
    color: '#1d4ed8'
    style: line
    points:
    - [1, 100.0]
    - [2, 100.0]
    - [3, 100.0]
    - [5, 100.0]
    - [7, 100.0]
    - [10, 100.0]
    - [15, 100.0]
    - [20, 100.0]
    - [30, 100.0]
    - [50, 98.0]
    - [70, 64.0]
    - [100, 11.0]
    - [150, 0.0]
    - [200, 0.0]
    - [300, 0.0]
    - [500, 0.0]
    - [700, 0.0]
  - label: Simulated blended pairs with a good fit (of 900)
    color: '#b91c1c'
    style: line
    points:
    - [1, 38.8]
    - [2, 35.9]
    - [3, 31.7]
    - [5, 27.1]
    - [7, 20.0]
    - [10, 13.6]
    - [15, 6.4]
    - [20, 3.8]
    - [30, 2.3]
    - [50, 1.2]
    - [70, 0.3]
    - [100, 0.2]
    - [150, 0.1]
    - [200, 0.1]
    - [300, 0.1]
    - [500, 0.0]
    - [700, 0.0]
evidence:
- {label: Data checked, value: 'Gaia DR4 epoch astrometry, 65 transits'}
- {label: Orbit against jerk + scan terms, value: orbit better by 92.7 (BIC)}
- {label: Simulated blended pairs that do as well, value: '2 of 900 with a good fit, 24 of 900 with any fit'}
- {label: Simulated dark companions, value: '100 of 100 pass, median score 76'}
- {label: Review, value: done by AI models; no astronomer has checked it}
---

## Findings

**This star passes the scan-angle test.** Two blended stars can look like a wobble, because they shift Gaia's measured position by an amount that depends on the scan angle. Eleven related entries by the same author report a test for this, and this page does not. The same public script (`scan_test.py`) was run here unchanged. It gives the other models six extra terms: sine and cosine of 3, 5 and 7 times the scan angle.

| Model compared with the orbit (chi2 63.4) | chi2 | Orbit better by (BIC) |
|---|---|---|
| Single star + scan terms | 460.3 | 327.5 |
| Acceleration + jerk + scan terms | 159.4 | 92.7 |

The script allows periods up to 15 years, and the fit stops at that limit, so the period stays unmeasured. With periods up to 300 years the margin is 94.3. Two harder versions also favor the orbit over the jerk model: by 112.3 with 2 to 7 times the angle, and by 58.1 with scan terms that change over time.

**How much a pass is worth.** The test was tried on simulated data with this star's real times, angles and errors.

- Of 900 blended pairs, 263 pass at a margin of 10. A bare pass therefore means little.
- 2 of the 900 reached this star's 92.7 with a good fit (chi2 per degree of freedom below 1.5), and 24 did with any fit. The best pair with a good fit scored 303.
- All 100 simulated dark companions like the one claimed here pass. Their median score is 76, and 20 reached 92.7.

**Fitting a blended pair directly.** Two stars in steady relative motion fit the data with chi2 per degree of freedom 3.9, against 1.2 for the orbit.

**Shape of the star images.** Gaia's `ipd_gof_harmonic_amplitude` is 0.060 for this star. Similar stars without a wobble have a median of 0.065 (681 stars, 55% of them at least as high as this one), and similar disturbed stars 1.8 (169 stars). A partly resolved pair would tend to raise it.

## What remains weak

- This does not measure the companion's mass or show that it is dark. Two ordinary stars orbiting each other would pass too.
- The simulated pairs are simple: Gaussian star images 45 mas wide, separations of 20 to 600 mas, brightness ratios of 0.02 to 1, drawn evenly in the logarithm. The counts are not the chance that this star is a blend.
- The margin of 10 was chosen for this check. The other entries state no number.
- These are the same Gaia data as the parent entry, not a new observation.
- AI models (Claude) did this work, and no astronomer has checked it.

The test and `orbit.py` are by the author of this entry (MIT license).
