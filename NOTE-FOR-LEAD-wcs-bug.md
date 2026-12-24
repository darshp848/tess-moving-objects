# For the lead: WCS fault in `search/load.py:129` (worker E, 24 Dec 2026, 08:46 UTC)

**Fault.** `get_wcs` does `w.wcs.crpix[0] -= 44` after `WCS(header)` is built. Astropy keeps a second copy of the reference pixel in `w.sip.crpix`. That copy does not move, so the SIP distortion is evaluated 44 columns away from where it should be.

**Fix.** Change the header before the WCS is built, as `search/known.py:106` already does:

```python
h = fits.Header.fromstring(meta['wcs'], sep='\n'); h['CRPIX1'] -= 44
return WCS(h).celestial
```

**Size, Sector 19 camera 1 CCD 2.** Position error -3.3 to +1.5 px in column, -0.7 to +1.7 px in row. Change of the error along a track in the column direction: median 0.44 px (largest 0.89) over 256 px, median 0.77 px (largest 1.44) over 448 px.

**Test on stars** (TIC, Tmag 8.5 to 10.8, 1 deg around five points; median of star centroid minus WCS, px):

| col, row | stars | shifted after building | shifted in the header |
|---|---|---|---|
| 1724, 1308 | 178 | +0.81, +0.13 | -0.17, +0.04 |
| 400, 400 | 137 | -0.41, -0.04 | -0.07, +0.10 |
| 1000, 1000 | 210 | -0.10, +0.03 | -0.08, +0.03 |
| 400, 1700 | 194 | -0.71, +0.07 | +0.33, -0.28 |
| 1700, 400 | 190 | +1.55, -0.71 | -0.12, +0.03 |

**What it touches.** Track shapes in the search lose some S/N. Sky positions of peaks, and so known-object matches and links between sectors, are off by up to about 1 arcmin. Injections go through the same WCS, so they cannot show it. Tables from `known.py` use the right form, so the two disagree with each other. `prior/full/fetch.py` has the same line.

I found this in my own code first, because Bienor sat 0.75 to 1.25 px from its JPL track. I read only this function and the lines that a search for `crpix` and `wcs` returned in `search/`. I did not test the effect on your pipeline.
