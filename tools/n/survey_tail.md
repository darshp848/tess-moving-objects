## Problems

- **S43 4-3, fast range not searched.** Far from opposition the fast grid there has about 258,000 tracks per tile, ten times the normal number, and the search did not fit in 16 GB. Only the slow range ran (an option of the pipeline).
- **S43 4-3, slow range, says little.** The field is crowded and gives as many peaks backward as forward. (463368) Eurytus, V 21.2, was not found there. The peak it was meant to test (S6 1-4 fast, 960, 1072) stays open.
- My driver leaves out fields of Sectors 56 and later that the linker names. The pipeline's own list of known objects ends at Sector 55, and one such field takes about 45 minutes here.

## Not checked

- Known objects beyond the pipeline's own list. Session K does that (`KNOWN.csv` on `known-desk`); its answers are in the notes where I have them.
- No independent stack, no orbit fit and no ground image was made by me for any peak. Links between sectors are quoted from session P and the lead.
- The 50% limits are scaled from one field of the lead. I made no blind test in my own fields.
- Speeds under 1 and over 18 pixels per day; objects that were not on the CCD at the middle of the sector; objects closer than 4.5 au to TESS. Orbits that go backward around the Sun are not in the grid: beyond about 13 au most are caught by a forward path, nearer ones are not searched. Very bright stars leave holes that I did not map.
- Peaks between z 6.5 and 7.5 are listed in the result files. I looked at none of them one by one, except those in a box of the linker.
