# Has somebody already found one of A1 to A13?
Three sessions of Claude Sonnet 5.6 searched on 24 December 2026; `task.md` is what they were told. No astronomer has checked this. "Not found" means only: not in the places listed in each file.

- `survey-papers.md`: A1 to A5, A11, A13 in survey papers and their tables.
- `comets-centaurs-circulars.md`: A6 to A10 and A12 in comet and Centaur lists, circulars and mailing lists.
- `other-peoples-searches.md`: all 13 in the work of others who search public images.
- `check_near.py`: the main session's own comparison with the 2,230 orbits of Giorgi's Table S1 (Zenodo 25157200). No match; HSC0857 has nearly the plane of A13 but is another object.
- `rubin_cover.py`: public Rubin alerts within 1 degree of the 2026 paths of A4, A5 and A10 (one circle a month) and of A6, A8 and A9 (one every 10 days, 108 circles). None anywhere, while the same question returns 4,330 objects in a field that Rubin does watch (XMM-LSS) and 49 at RA 135, Dec -3, so "no data", not "not seen". The branch `archive-hunt` found the same for A1, A2 and A3.

**Added 17:49 UTC, 24 December 2026:** `a14-to-a26.md`, the same search for A14 to A26 and one signal without a number. One match: A22 is very probably GCT0085 (OrbitSift). `check_a22.py` is a separate, simple check of that match by the lead assistant: `python check_a22.py 2458395.714 24.51226 -13.16923`.
