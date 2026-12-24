# Checklist for a future find

Made on 24 December 2026 by an AI session; no astronomer has checked it. It joins our own rules (`CLAUDE.md`, `CHECKS.md`, `tasks/mpc-report.md`) with habits seen in entries of the public list SkyDex (marked **S**, source paths in `tools/THIRD-PARTY.md`). Tick, or write "not done" and why.

**Before looking**
- [ ] The rule, the limit and the words for each outcome are pushed before any image is opened. One commit for the rule, a later one for the result.
- [ ] The same steps have found a known object of like distance and brightness.
- [ ] The same steps have been given a wrong answer and refused it.

**The signal**
- [ ] Count of the reversed search next to the count of the real one, also when it is not zero. **S:** the control of one entry found more false pairs than real ones, and the entry says so.
- [ ] Known objects, asteroids, bright stars, chip edges (under 20 pixels: do not use the place) and copies inside the camera are checked.
- [ ] How many fields, speeds and objects were tried before this one stood out? Any chance that is quoted says whether this is counted.
- [ ] The strength holds without its best night.

**The orbit** (`python tools/splits.py POSITIONS --name X --out tools/results`)
- [ ] Every telescope code is right, times are the UTC middle of the exposure.
- [ ] Not flagged: no night misses the place that the other nights predict.
- [ ] The column "would notice a miss of" is read. A night with a large number there has *not been tested*, whatever its sigma says.
- [ ] **S:** odd and even positions, each year, each telescope and the strongest positions left out: does the orbit stay?
- [ ] **S:** quote the range over all allowed orbits, not only the best orbit and its formal error.
- [ ] **S:** rivals had their chance with extra free numbers: a night from another source, an offset of one telescope, a time error.
- [ ] Bad chi-square but no night flagged: the errors are too small, or something is wrong with all of them. Do not raise the errors to make it pass. Find out.
- [ ] At least two groups of nights a year or more apart can each be left out and predicted.
- [ ] A second orbit program gives the same answer. (Ours failed once on nights nine years apart; the comparison showed it.)

**The measurements**
- [ ] A second session measured the images with its own code, without seeing the first numbers. Differences are explained, not averaged.
- [ ] **S:** zero points come from stars of similar brightness and color in the same image, and the share of such stars that are off by as much as the object is stated.
- [ ] Images that should show the object and do not are listed.

**Known to others?**
- [ ] Minor Planet Center orbits, daily update and isolated tracklets, JPL, SkyBoT, SkyDex, OrbitSift and recent papers, each with the date, and each check tried on one known object first.
- [ ] If anyone has measured it, that comes first in the text.

**The text**
- [ ] The weakest point stands in the first lines, with what would decide the matter. **S:** each entry has "not done" and "decisive test".
- [ ] A rule added after seeing results is named as such. **S**
- [ ] Results of one session only are named as such.
- [ ] **S:** a dated section "Corrections", old numbers kept.
- [ ] Never "discovery", "new" or "confirmed" for our own objects. Say who has checked: so far no astronomer.
- [ ] Nothing is sent anywhere without the owner's own yes.
