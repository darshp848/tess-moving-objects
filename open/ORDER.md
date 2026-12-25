# Order of follow-up (session open-1)

Written 2026-12-25 00:23:45 UTC, before any outside image was opened. Read so far: the peak files of the survey, a list of which DECam, Mosaic3 and Bok chips exist (Legacy Surveys DR11 table) and which neighbouring TESS chips hold the orbit cloud. The lists are in `open/images.json` and `open/sectors.json`.

**What the peak files say.** All 64 have light in both halves of the sector, but unevenly in some: C33 (S/N 10.1 and 1.8) and C41 (9.0 and 0.0) rest on one half; C24, C42, C18, C52 and C65 lean to one half; C63 leans to the second. Reversed peaks over 7.5 in the same field and mode: three for C54, two for C57, C44 and C68, one for C5, C12, C19 and C61, none for the others (one for all of S46 1-4). S46 1-4 holds 40 forward peaks over 7.5 against 1 reversed.
Clouds are 4 to 9 arcsec wide at mid-sector and at most 660 x 190 arcsec (1 sigma) at 60 days, so near the sector one DECam chip holds nearly all of a cloud.

**Order, and why:** first where the cloud is small and the images are far deeper than the signal, because there a miss is as clear as a find.

1. **Neighbouring TESS sectors with a predicted box of some pixels** (12 signals): C13 (S42 3-1), C25 (S46 1-2, S45 2-2), C39 (S45 2-4, S44 4-2), C40, C45, C51, C52, C62, C64, C65 (S45 2-1, then S44 4-2), C69 and C72 (S43 2-2, then S42 4-1), C78 (S70 4-2). Boxes in `open/sectors.json`.
2. **DECam, whole cloud on deep images, several nights or bands** (by depth against V): C7, C77, C24, C36, C56, C73, C76, C17, C66, C9, C79, C55, C78, C80, C18, C12.
3. **DECam, one night or part of the cloud:** C34, C15, C28, C48, C63, C53, C21, C37, C42, C41.
4. **CFHT and others** where the archive list (still running) names an image within 60 days.
5. **ZTF, single images and sums within 32 days,** north of declination -28 and outside groups 1 and 2, brightest first: C16, C33, C59, C6, C4, C5, C19, C27, C10, C35, C46, C44, C49, C67, C61, C54, C47, C50, C57, C2.
6. **South, no camera image found:** C38, C68, C70, C71, C74, C75. For these only a later TESS sector is left (large region, weak test).
7. With any survivor of 1 to 5: other years, predicted places first.
At the same time the first sector of each signal is loaded again and cleaned with a separate program (rules F3 and F4), S46 1-4, C33, C41, C24 and C68 first.

A signal that is settled as false in one step is not followed in the next.
