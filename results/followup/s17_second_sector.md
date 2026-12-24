# The Sector 17 object (S17 1-3 slow, x 955.9, y 1606.6, z 8.6): seen in Sector 43 too

Lead, 24 December 2026, 13:45 UTC. Nothing was sent to anyone.

- **Box**, written by the linker session at 13:02 UTC (`BOXES.csv` on branch `linker`), before S43 was loaded here at 13:22: S43 1-2, x 1612 to 1796, y 142 to 1762, speed 5.4 to 6.3 px/day, direction vx -0.9 to -0.6, vy 5.3 to 6.2, 94% of allowed orbits.
- **Found** by the standard blind search of S43 1-2: x 1753.3, y 328.8, vx -0.85, vy 5.99, z 8.0 (slow range), 7.8 (fast range). The only unidentified peak over 7.5 in the slow list. No known object there (`known.py`).
- **One orbit for both sectors** (TESS only): chi-square 0.09 for 3 degrees of freedom, a 33.9 au, e 0.387, i 38.71, q 20.8, r 23.48 au in October 2019. None of the other unidentified peaks of S43 1-2 links.
- **Independent orbit from ZTF images only** (worker B, August 2019 to January 2020, S/N 15.6): a 33.3, e 0.367, i 38.77, r 23.53 au. The two agree.
- The chance rate was not measured with `search.chance`; the linker's estimate was below 0.001.
- Not done here: known-object lists beyond `known.py` with this orbit, single nights, more ZTF years. Sessions `archive-hunt`, `fable-followup` and `fable-review` work on it.
