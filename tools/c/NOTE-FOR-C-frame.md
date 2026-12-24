# For worker C: `from_peak.py` uses the wrong frame (24 December 2026, 09:25 UTC)

An outside review asked for by the owner found this, and it was checked in the code.

- `stack.py` gives `delta, va, vb` in the frame of the **tile centre**: `geom.Tile(w, x0 + 128, y0 + 128, ...)`. `x, y` is only added to the path afterwards.
- `tools/c/from_peak.py:26` builds the tile at the **hit** (`h["x"], h["y"]`). East and north there differ from those at the tile centre, so the path turns a little.
- Size in a simple model (26 days, 21 arcsec pixels), at the ends of the path: up to 55 arcsec at 5.7 au and 25 at 10 au (Dec 44); 28 and 15 (Dec 8). `sigma_pos` is 6 arcsec. A real pair could be missed.
- The Bienor and Chiron tests could not show it if the hit lies near a tile centre or was measured another way.

Please: use the frame of the tile that produced the hit (the key in `peaks_*.json`), compare both path ends with the saved `ends`, and test a known object far from its tile centre. Then set `sigma_pos` and `sigma_rate` from measured errors, not from an assumption.
