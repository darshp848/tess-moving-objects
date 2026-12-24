## Problems

- **S43 4-2, S43 4-3 and S45 4-2: fast range not searched.** Far from opposition the fast grid has up to 270,000 tracks per tile, ten times the normal number, and the search did not fit in 16 GB. Only the slow range ran (an option of the pipeline).
- **S43 4-2 and S43 4-3 say little in the slow range too.** They give as many peaks backward as forward, or more. In S43 4-2 none of 27 listed objects brighter than V 22 reached z 7.5. The peaks they were meant to test could be missed there. The one from S6 1-4 (960, 1072) was settled elsewhere: worker D has it in Sector 46 (z 11.4) and the lead confirmed it from the ground.
- **Sectors after 55.** The frozen code computes the paths of known objects only to Sector 55, so S62 2-4 stopped once after loading. I left the code as it is and made the missing files with the lead's later version of the same tool (`tools/n/states_late.py`). My driver left out all fields of Sectors 56 and later that the linker names, because one takes 45 minutes or more.
- **Weak slow peaks are lost.** The frozen search refines only grid peaks above 6.0. The owner's review found that with a floor of 5.0 it finds 42 instead of 33 of 46 planted slow objects of true S/N 6.5 to 7.5 (`ADVICE.md`, 17:25 UTC; branch `methods`). I was told not to change the pipeline, so all my slow counts have the floor of 6.0, and an empty slow box between z 6.5 and 7.5 says less than it seems.
- **The reversed count is not a fair measure of chance in the fast range.** The review session found that crossing asteroids lift forward tracks at 14 px/day and more, but not reversed ones (`ALERT-FABLE.md` on `fable-review`). Its rate from shuffled images is about 1.2 false forward peaks per field at z 7.5 or more. So the surplus of forward over reversed peaks above must not be read as real objects, and no fast peak under about z 9 is called strong here. In the slow range the reversed count is fair as far as that session tested.

## Asteroids that cross the fast peaks

`results/part-c/cross_n.csv` lists, for each fast peak of z 7.5 or more, the catalogued asteroids to V 22.5 within 1.5 px of its path (code `tools/n/cross.py`, method of the review session). What they explain is in the notes above. None crosses any of the four peaks of the first object.

## Two kinds of V in this report

The tables give V from the light in the stack, without a correction for light that the star removal takes away. The V in "Main results" comes from the S/N of planted objects in the same field. For fast peaks the first is about 0.7 mag fainter. Both assume V - T = 0.65.

**Check on known objects (18:37 UTC, all result files on all branches):** for known objects found blind, V from planted objects minus the listed V is -0.01 mag in the middle for 68 fast matches of z 7.5 to 12 (68% between -0.46 and +0.31), and -0.28 for 172 slow ones (-0.58 to -0.03). Only found objects count, which favors bright moments. So the scale of the planted objects agrees with the catalogs, and the V in the tables is too faint. For the four-sector object the scale of the planted objects gives V 21.9 in 2019; DECam gives r 22.2 to 22.4 and g 22.6 to 22.8 (review on `survey-e`, header zero points), so V about 22.4 to 22.5. I did not find the reason for the 0.5 mag. The known object 2026 BS14, listed at V 21.7, has about the same S/N as this one both in S9 (z 9.2 and 9.9) and in the DECam images, so its listed V may be too bright as well.

## Not checked

- Known objects beyond the pipeline's own list. Session K does that (`KNOWN.csv` on `known-desk`); its answers are in the notes where I have them.
- No independent stack was made and no ground image was looked at by me for any peak. The orbit of the four-sector object was fitted with session P's code and with one of my own; both use the same peaks. The other links are quoted from session P and the lead.
- For the four-sector object: the DECam images themselves (I took the eight places as the review on `survey-e` gives them and measured nothing again); how often chance would give the TESS links (the ground images make this less important; session P and `safeguards` count it for pairs); copies of a source inside the camera in the pixels (I tested only the catalogued objects brighter than V 17, `results/part-c/copy_n.json`); the true error of a TESS point (I assumed 4.2").
- The 50% limits are scaled from one field of the lead. I made no blind test in my own fields.
- Speeds under 1 and over 18 pixels per day; objects that were not on the CCD at the middle of the sector; objects closer than 4.5 au to TESS. Orbits that go backward around the Sun are not in the grid: beyond about 13 au most are caught by a forward path, nearer ones are not searched. Very bright stars leave holes that I did not map.
- Peaks between z 6.5 and 7.5 are listed in the result files. I looked at none of them one by one, except those in a box of the linker.
