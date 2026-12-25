# How the new positions of A11 were accepted

25 December 2026, 00:22 UTC. Made by AI programs; no astronomer has checked it.

Two systems searched the archives without seeing each other: GPT-6.3 Astra (`assistant/reviews-by-gpt/cloud-link-a11-a14.md`, positions in `report-2/gpt-positions.json`) and Claude Opus 5.6 (branch `link-1`). A position goes into the report file only if both see the object at S/N 5 or more in that single image, their places differ by at most 0.15 arcsec per axis and 3 times the combined error, their times agree within 1 s in UTC, and neither doubts the image. ZTF and Mt Lemmon images of A11 stay out: S/N 5 to 7, errors 3 to 5 times larger, one doubted by GPT. The rule is in `report-2/accept.py`. The Claude place is written, with the larger of the two errors.

Seven images of A11 pass: CFHT 1522055 and 1525521 (2012), Mosaic3 k4m_160126_032550 (2016), CFHT 2164376, 2165468, 2165469 and 2229696 (2017). Largest difference: 0.035 arcsec (the 2016 image), 0.013 for the others. With the seven older ones the file has 14 positions on 10 nights.

**Time of the Pan-STARRS warps of A14.** The two systems differ by 35 s. The number at the end of the warp name is the start in UTC (56621.30487 is 07:19:01); the header field that Claude read is in TAI. So GPT is right: UTC middle = TAI start - 35 s + half the exposure. Corrected before use.

**Who took the images.** CFHT 2017: CFIS, a survey of the whole northern sky. CFHT 2012: program 11BF25, "Trojans and Plutinos as probes of planet building", a survey for distant objects; that team may have seen A11 without its being in the public lists. In no image was the telescope pointed at A11 (it is 7 to 41 arcmin from the middle).
