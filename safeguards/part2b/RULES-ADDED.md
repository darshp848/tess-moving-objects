# Part 2b: added rules

24 December 2026, 17:24 UTC. Written before any image was opened by this session and before any S/N was computed.

- The per-image values of A21, A22, A11 and A13 are not on file (checked in the branches survey-e, survey-b, identity-2). All images are measured again, with the published loader (`tools/b/ztf_stack.py`, `load`) and the published cuts of each test. The image lists are asked again from IRSA.
- The bundles of orbits of the published tests are not on file either. They are built again: the sampler of `years.py` (branch survey-e) runs on the images of the EARLIER windows only, started around the published state with a wide prior. 400 orbits of it, each moved by up to 1.5 arcsec, are the "set" of the next window. This is a rebuilt set, not the published one.
- **F** = the best orbit and shift of that set on the full window, frozen, one night removed. **R** = highest S/N over the whole set again. Also given: **P** = S/N at the published final orbit with no search at all, and P with one night removed. The lowest F decides, as in RULES.md.
- "Comes back within 10%": the highest S/N over the rebuilt set against the published S/N of the same window.
- Displaced searches: the same set moved to 200 places inside the cutout, clear of the bundle where the cutout allows.
- "Holds, place known" needs a place fixed "by other data before". For a forward window this is the bundle from earlier windows, and its 95% length must be under 2 arcsec from the middle (4 arcsec in all). For A13 the orbit with the single-image nights (`A13_orbit_final.json`) is a second, independent place.
- Planted sources: put into the raw difference images with each image's own PSF, before the matched filter. (a) even over all nights at the object's own flux; (b) in the one night with the most weight only, scaled so that the full sum is about 9. Then exactly the same search and the same removal, with the set moved to the planted place. Three empty places each, for A21 and A22.
- The windows that made the first orbit (A21 -60 to 60 days, A22 0 to 16, A11 +-33, A13 window 1) are given too, but were used to make the orbit, or were found by a search over many orbits. For these only P and its removals are measured, if the rebuilt search is not possible. They do not count for the verdict of the object.

24 December 2026, 17:26 UTC. Two additions, still before any S/N (only image lists are arriving).
- The set follows each published test: A21 and A11 400 orbits with shifts up to 1.5 arcsec and 200 displaced sets; A22 3,000 orbits, no shifts, 300 displaced sets at 15 to 60 arcsec; A13 400 orbits, no shifts, 500 displaced sets at 25 to 95 arcsec (published: 2,000 at 25 to 170; the cutouts here are smaller).
- The published cuts mask every pixel beyond 5 sigma (A22: 6 sigma) in a single image. A false source in one night may be removed by that limit alone. So planted test (b) is run twice: with the limit, as published, and without it, scaled to a full sum of about 9. The second one tests the removal of nights.

24 December 2026, 18:25 UTC. After a look at the planted tests of A21, A22 and A11 and the first run of A13. Three entries.
- The even planted sources (a) come back 10 to 20% fainter in S/N than the objects themselves, at every sum. Suspected cause: the published loader moves the PSF by a fraction of a pixel with linear interpolation, which blurs it. So (a) is run a second time with cubic interpolation, same places, same flux. Both are reported. The first result is not taken back.
- A13: my image list left out days with less than 70 deg to the Sun; the published list did not. 22 images were missing and window 3a had 68 images against 86. The list is made again without that limit and A13 is measured again. First run, for the record: 3a S/N 9.37, lowest 8.38; 3b 18.87, lowest 18.24 (18 images not fetched).
- A few images got no answer at the first look (A21 1, A11 3). If they arrive, the object is measured again and the change is given.
