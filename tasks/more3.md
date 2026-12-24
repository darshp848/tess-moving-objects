# Three more sessions, 24 December 2026, from about 15:10 UTC (ideas from a review by Astra)

Read `CLAUDE.md` and `BRIEF.md` (main), then on `origin/lead`: `STATUS.md`, `PROTOCOL.md`, `FOLLOWUP.md`, `results/OBJECTS.md`, the end of `ADVICE.md`; and the last section of `METHODS-PAPERS.md` (main). All rules there apply. Send nothing to anyone. No personal detail of the owner in any file or request. Own machine, own branch made from `origin/lead`; never push to `main`, `lead` or another session's branch. Push after every step, and push every rule BY ITSELF before the pixels or lists it judges are opened. Take times from the machine's clock. At most 4 parallel requests to one host. The run ends at 19:45 UTC; final file by 19:00. Stay inside your turn while there is useful work: the machine pauses a few minutes after a turn ends. Nobody answers questions: choose, write it down, go on.

Every pilot below may fail. A clean "this does not help, and here is the number" is a full result. Do not change a threshold after seeing what it does.

## Session Q (Opus): who else has seen our objects, then A13 from the ground. Branch `identity-2`
**Part 1, one to two hours.** Our checks compare orbits or places at OUR dates. Cerati's paper shows that this missed 14 objects already known from short arcs. Do it the other way round:
1. Objects: A2 to A13 of `results/OBJECTS.md`, and every two-sector link in `LINKS.md` on `linker` that is still unnamed. Start with A13 and HSC0857 (published by Giorgi; same orbit plane within 0.04 deg, still open).
2. Published positions: OrbitSift version 6 of 22 December 2026 (`https://arxiv.org/e-print/2611.14330v6`, folder `anc/`: 11,018 positions of 557 names; read its `README.txt`), Giorgi's measured positions, the MPC's observations of distant objects with short or poor orbits, the isolated tracklets. Signal 3 (A1) is done: nothing within 0.19 deg at the same moment.
3. For each published object: carry our orbit, with its error region, to THEIR dates (first, middle, last). Keep pairs that could agree, then fit both sets of positions together. Same object: every TESS place within 21 arcsec, ground scatter up by less than 0.15 arcsec, and no equally good fit among 1,000 shifted copies of the track. A fit that does not converge is "undecided", never "no match".
4. Known-answer test first: the four matches session F found (`identity_sweep_F.md` on `fable-followup`) must come out again.
**Part 2, rest of the time: A13** (S20 1-1 slow (1120.4, 1823.7) with S47 1-1 (1704.9, 1823.1)), unless part 1 names it. Fit both TESS tracks together. ZTF difference images g, r, i within 45 days of each sector: fit the first season over the allowed orbits, freeze the orbit, predict the other season. Pass: S/N 7 or more in the first, 5 or more in the predicted season, and fewer than 0.5% of 2,000 shifted tracks as good. If a good orbit comes out, look for single nights in deeper archives with a rule of their own.
Final file `IDENTITY-2.md`.

## Session T (Opus): three sectors added together. Branch `three-sector`
Now a peak must pass alone in one sector and again in another. An object just too faint in each is lost. Pilot on S19 camera 1 chip 4 with S59 1-4 and S73 1-3:
1. Keep first-sector slow peaks down to S/N 6.0. For each, carry the allowed bound orbits to both later sectors and add up the evidence of all three WITHOUT asking either later sector for a peak of its own.
2. Before opening the later sectors for real peaks: plant 400 objects before star cleaning, V 21.5 to 23.0, and repeat everything with the predicted places shifted (at least 500 shifted sets). Write down the pass line first; suggested: joint S/N 10 or more, each later sector 3 or more, fewer than 0.1 false ones expected in the whole pilot. Count the many paths tried.
3. Known answers: peak 4 (S19 1-4 (71.9, 1900.3)) and known distant objects in the field must come back.
4. Report the gain in magnitudes at 50% found, against the present rule, with its error. Under 0.15 mag: stop there and say so. Otherwise run the real peaks once, then a second set of fields seen in three sectors.
Final file `THREE-SECTOR.md`.

## Session X (Opus): tracks that cross from one chip to the next. Branch `chip-gap`
Our search takes one chip at a time and needs the object on it at mid-sector. Tracks that cross the gap are lost, most of all the faster ones (6 to 18 pixels a day), which Han et al. did not search either. Pilot on S22 and S23, camera 1, the boundary between chips 3 and 4:
1. A strip of 250 pixels on each side. Follow every allowed motion in sky coordinates onto the neighbour chip with the WCS of both, also paths whose middle lies in the gap.
2. Before the real search: plant 400 crossing tracks before star cleaning. False alarms: shuffle blocks of time while keeping the forward motion inside each block, not only reversed tracks (`review/reversed/README.md` on `fable-review` shows why). Pass line, written first: S/N 8 or more, each chip 3 or more, fewer than 0.1 false ones expected in the pilot.
3. Known answers: known asteroids and Centaurs that cross the boundary in these sectors.
4. Then the real search, once; known-object check of what passes; second sector for what is left. If it works, go on with other boundaries near the ecliptic, those with a second sector first.
Final file `CHIP-GAP.md`.
