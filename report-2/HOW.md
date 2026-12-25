# How the new positions of A11 and A14 were accepted

25 December 2026, about 00:28 UTC. Made by AI programs; no astronomer has checked it. Nothing was sent.

Two systems measured the same archive images without seeing each other's places: GPT-6.3 Astra, and a Claude session (branch `second-1`, places locked at 00:23:42 UTC, `second/positions.json`). A position goes into a report file only if
- both see the object at S/N 5 or more in that single image, and second-1 labels it "seen" (all its rules hold);
- the places differ by at most 0.15 arcsec per axis and at most 3 times the combined error; the times agree within 1 s in UTC;
- GPT names no doubt about the image.

The Claude place is written, with the larger of the two errors. The program is `report-2/accept.py`. Its limits were written after the places of GPT and of an earlier Claude session (branch `link-1`) had been compared, but before any place of second-1 was known. After that it was made stricter: link-1 alone no longer counts.

**A11** (file f1eaf9a75d3b46bb): 7 new positions, 14 in all, 2010 to 2018. Out: CFHT 2164376p (2017-08-18; second-1 finds a faint fixed source within 1 arcsec, S/N about 5 where the object has 59), the Mosaic3 image of 2016-01-26 (second-1 could not fetch it; link-1 found it 1.34 times as wide as the stars), Pan-STARRS 2012-12-30 and ZTF 2023-10-21 (S/N 4.5 and 5.0, "weak"), ZTF 2020-09-20 and Mt Lemmon 2021-11-28 (a fixed source at the place). The first version of this file on this branch had two of these images in it; it was made before second-1 was done.

**A14** (file 983484f01605566a): 8 new positions, 29 in all, 2009 to 2021. Out: CFHT 2570633p (2020-12-17, S/N 4.2, 4 sigma off the orbit in the fit of GPT).

**Time of the Pan-STARRS warps.** The header time is the start in TAI (UTC = TAI - 34 or 35 s). GPT and second-1 agree on it within 1 s; link-1 had not converted it, so its three A14 times were 35 s late and are not used.

**Who took the images.** CFHT 2017: CFIS, a survey of the whole northern sky. CFHT 2012: program 11BF25, "Trojans and Plutinos as probes of planet building", a survey for distant objects; that team may have seen A11 without its being in the public lists. ESO 2011: aimed at the known Centaur 2000 QC243, not at A11.

**A mistake.** From 00:21:25 to 00:22:39 UTC this branch (commit 3741b24e) held the places measured by GPT while second-1 was still measuring the same images blind. They were removed and are still in the history. The log of second-1 shows no fetch of this branch up to 00:22:37; the rest will be read when it ends. GPT's report and places follow here when second-1 is done.
