## Problems

- **S43 4-2, S43 4-3 and S45 4-2: fast range not searched.** Far from opposition the fast grid has up to 270,000 tracks per tile, ten times the normal number, and the search did not fit in 16 GB. Only the slow range ran (an option of the pipeline).
- **S43 4-2 and S43 4-3 say little in the slow range too.** They give as many peaks backward as forward, or more. In S43 4-2 none of 27 listed objects brighter than V 22 reached z 7.5. The peaks they were meant to test could be missed there. The one from S6 1-4 (960, 1072) was settled elsewhere: worker D has it in Sector 46 (z 11.4) and the lead confirmed it from the ground.
- My driver leaves out fields of Sectors 56 and later that the linker names. The pipeline's own list of known objects ends at Sector 55, and one such field takes about 45 minutes here.

- **The reversed count is not a fair measure of chance in the fast range.** The review session found that crossing asteroids lift forward tracks at 14 px/day and more, but not reversed ones (`ALERT-FABLE.md` on `fable-review`). Its rate from shuffled images is about 1.2 false forward peaks per field at z 7.5 or more. So the surplus of forward over reversed peaks above must not be read as real objects, and no fast peak under about z 9 is called strong here. In the slow range the reversed count is fair as far as that session tested.

## Asteroids that cross the fast peaks

`results/part-c/cross_n.csv` lists, for each fast peak of z 7.5 or more, the catalogued asteroids to V 22.5 within 1.5 px of its path (code `tools/n/cross.py`, method of the review session). What they explain is in the notes above.

## Not checked

- Known objects beyond the pipeline's own list. Session K does that (`KNOWN.csv` on `known-desk`); its answers are in the notes where I have them.
- No independent stack, no orbit fit and no ground image was made by me for any peak. Links between sectors are quoted from session P and the lead.
- The 50% limits are scaled from one field of the lead. I made no blind test in my own fields.
- Speeds under 1 and over 18 pixels per day; objects that were not on the CCD at the middle of the sector; objects closer than 4.5 au to TESS. Orbits that go backward around the Sun are not in the grid: beyond about 13 au most are caught by a forward path, nearer ones are not searched. Very bright stars leave holes that I did not map.
- Peaks between z 6.5 and 7.5 are listed in the result files. I looked at none of them one by one, except those in a box of the linker.
