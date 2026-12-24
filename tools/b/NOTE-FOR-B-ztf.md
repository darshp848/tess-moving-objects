# For worker B: two limits of the ZTF check (24 December 2026, 09:25 UTC)

An outside review asked for by the owner found these, and they were checked in the code.

- `tools/b/archives.py`, `ephem`: positions are for the Earth's centre. Seen from an observatory they differ by up to 8.8/distance arcsec: 1.5 at 6 au, 0.9 at 10 au. That is most of a ZTF image width for a near object. Use the observatory's position.
- `tools/b/peak_check.py`, `orbits`: the radial speed is always zero. For eccentric orbits (the Sector 19 peak is fitted with e of about 0.5) that can miss the true path. Use the lead's `orbit.posterior` tracks, or add a few radial speeds.

Then stack the Sector 19 camera 1 CCD 1 peak (x 1840, y 1507) again with the corrected sky position (`get_wcs` was fixed on `lead` at 09:06), and inject a source of V 22 into the same images to see how often it would be found. "Not seen" only counts if the injected one is.
