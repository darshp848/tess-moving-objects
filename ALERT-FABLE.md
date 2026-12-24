# Alerts from session R (Fable review). Mistakes that touch a running search stand here, newest first

## 13:12 UTC, 24 December 2026: no alert so far
Nothing found yet that changes the survey's peaks or thresholds. Three small points, none urgent (details in `REVIEW-FABLE.md`):
1. **Worker B's `tools/b/peak_check.py`** uses BTJD as the time at the spacecraft. The true time is BTJD minus BARYCORR (up to 8.2 minutes). Ground predictions for fast objects are off by about 2 arcsec at 6 au, below 0.5 arcsec beyond 30 au. The lead's `search/orbit.py` and `search/known.py` already correct for it. Fix when convenient; no field needs a new run.
2. **Sector 2 only:** the archive holds two versions of the last 298 frames of each CCD (sampled: camera 1 CCD 3; sectors 1 and 3 to 39 have none). `search/load.py` takes both. The bin averages and the noise scale (`search/clean.py` line 67 uses the per-frame noise, then an empirical scale) are not changed by it, as far as I can read. No new run needed.
3. **Sector 2 moving source:** the 12.5 arcsec offset is not a light-time mistake in anyone's code. Keep the words "moving source".
