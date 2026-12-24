# Protocol of the independent linker (session B)

**24 December 2026, 09:38 UTC. Written after region A (sparse), before any look at region G (longitude 80 to 100, latitude -10 to +6) or its controls.**

Input: `virtual_object_flag = 0`. A detection is dropped when another one lies within 0.7 arcsec on a date more than 3 days away (star),
when more than 5 one-date detections lie within 15 arcsec (clump), or when a second one lies within 0.5 arcsec in the same visit (static).
Pairs: gap 1.2 to 4.8 h, motion that a bound orbit at 5.4 to 30.5 au can give, G within 0.6 mag.
Links: seeds from two pairs 4 to 100 days apart, `link.py` with its default settings.

- **Accepted link:** at least 4 visits (3 days or more apart), at least 7 detections, chi2 per degree of freedom below 2 (sigma 0.08 arcsec).
- **Weak link, listed but never called a candidate:** 3 visits, at least 8 detections, chi2 per degree of freedom below 1.
- Outside 5.5 to 30 au (semi-major axis below 5.5 au: mostly Jupiter Trojans): counted apart.
- Controls: 2-day blocks of the sky moved by random 0.15 to 0.5 deg offsets, with the true and with the mirrored Gaia orbit. Same thresholds.

Region A was used to tune the cuts, so its counts are not a blind test. Region G is.
