# Blind second measurement of the source near the S1 bright peak (A20)
Written 18:12 UTC, 24 December 2026, by worker M (an AI session). The checker was a second helper of the same session with its own code.
- I made 25 sets of ten places (`places.csv`): one follows the source that the first helper had measured, 24 are the same path moved by 14 to 100 arcsec. Each set has its own constant error of up to 1.5 arcsec per axis. The checker did not know which set was the true one, and was told that perhaps none was.
- The checker wrote the rule (`rule.txt`, 17:54 UTC), passed its own control with planted sources (18:06 UTC), and then measured the sets.
- **Result: it named set 11. The key (`key.json`, sha256 begins 71ba537c68edf8fed6df, noted before the test) says 11.** Statistic 16.7, best other set 3.9, limit 5.6.
- **What this shows:** a source moves along this path on ten images of seven nights in autumn 2017. It has a core and light to one side (north-north-west); the core alone is wider than stars.
- **What it does not show:** the images are the same ones, so it is a second reading and not new data. It does not test the link between this source and the TESS peaks, and it does not say whether the object is known.
