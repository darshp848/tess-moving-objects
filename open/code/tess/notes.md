**What this part can and cannot say.** A neighbouring TESS sector is about as deep as the first one, so a signal of S/N 8 to 9 gives only 3 to 5 there. "Not seen" is then no proof that it is false. The table shows how often planted copies came back; F2 is given only where 95% of copies 0.5 mag fainter came back, and nowhere else.

**S46 1-4: 40 forward peaks against 1 reversed.** Checked against the catalogue: about 16,000 listed asteroids down to V 24 cross this chip in the sector, nearly all in the main belt. Their median motion is (+1.6, -29) pixels per day. The unexplained peaks move the same way (direction -91 degrees, spread 104 to 72 for the middle half), and their number rises up to the speed limit of the search (18.4 pixels per day). For each path the light of listed asteroids that falls into the star image was added up:

| paths | number | mean lent light (e/s) |
|---|---|---|
| forward peaks, S/N 7.5 or more, no name | 36 | 0.211 +- 0.015 |
| forward peaks, S/N 6.5 to 7.5, no name | 309 | 0.145 +- 0.004 |
| same speeds, moved by up to 300 pixels | 631 | 0.029 +- 0.001 |
| reversed peaks | 76 | 0.036 +- 0.004 |
| reversed, moved | 318 | 0.024 +- 0.001 |

A source of V 22.5 gives 0.27 e/s. So listed main-belt asteroids supply about seven times more light on the peaks than on moved paths, enough for most of the light of a typical peak. The excess is best explained by faint asteroids that share a path for some days, one after the other. No comet, planet or glint is needed. Doubts: catalogue brightness is good to a few tenths of a magnitude, the cleaning takes away part of this light, and a real slow object can also be crossed by asteroids. Single signals are therefore judged by the test "without catalogued asteroids" in table 2b.

**Fault found in the orbit cloud.** `open/code/cloud.py` drew the radial speed around zero as seen from TESS and so missed part of the orbits, mostly in S46. The tables here use the repaired version (`open/code/tess/cloudfix.py`).

**The separate cleaning** was tuned on one known object, 2016 ND21 in S46 1-4: a plain running median gave S/N 9.9, the version used here 13.7, the survey 16.0. C24 was judged with the running median (copies of its brightness gave S/N 9 or more there).

**F4 is rarely possible.** For signals of V 22.3 and fainter, copies of the same flux reach S/N 6.5 in the separate cleaning in only a third of cases. The rule asks for 95%. Peaks of a survey are also picked for lucky noise, so a somewhat lower S/N on the reload is normal.

**C17 and C73: no useful second sector.** Written 25 December 2026, 01:40 UTC, before any such frame was opened. With their present orbits the chips that hold them are, for C17: S36 1-3 (expected V 23.7), S64 1-4 (24.7), S91 2-1 (25.5); for C73: S2 1-3 (V 23.5, box 315 x 11 pixels), S72 3-4 (25.1). The rule needs S/N 6. Copies of V 23.2 gave S/N 1.6 to 3.8 on the chips tested here, so a source of V 23.5 cannot pass and a miss would say nothing. These frames were not loaded.

**S46 1-4, signal by signal.** C40, C45, C52, C62 and C64 are false (F3, the summed light is longer than a star). C51 and C65 lose their S/N in the same way when the asteroid hours are left out; they are caught only by rule F5, which was written after these numbers were known. C39 stays: star-like, both halves alike, hardly touched by listed asteroids. C40 and C62 are lent light from the same asteroid, (235307) 2003 UX112. In C64 the last eighth of the sector was spoilt by my cleaning (strong negative light) and was left out for signal and copies alike.

**C41** meets no written rule, because its path leaves the chip in the second half and only 64% of copies reach S/N 6.5. Still, S/N 1.8 is lower than 95% of the copies give, and the survey's light came from one half only.

**C28 is in a second sector.** Sector 8 2-4, S/N 48, box pushed before loading. The two TESS tracks alone put it 3.2 arcsec from the DECam source of 23 January 2021. One orbit through all: q 17.87 au, e 0.971, i 55.15 degrees, chance 0.95 (`joint28` in `open/tess.json`). Doubts: the planted copies in this wide bundle came back much weaker than the source (reason not found), the width of the picture was not measured, and a second program has not repeated it.

**C76 is in a second sector.** Sector 107 1-3, S/N 6.3 in a box of under 0.1 pixel, just over the limit of 6. No known object of the right kind lay in that window. Asteroid hours there: 4 of 689.

**C39 has weak light in two more sectors.** S44 4-2 gives S/N 5.8 and S45 2-4 gives 3.8, both under the limit of 6. All three tracks lie on one orbit (chance 0.94, r 12 au, i 21 degrees). That comparison was made after both peaks were known. It stays open.

**C78 is not in S70 4-2** on the orbit with its two ground places: S/N 0.3, lower than all 60 planted copies (V 22.55 and 23.05). F2 as written asks for more, so C78 is not called false here.

**Credit.** C28 is DSO0004, listed by Frank Liao on SkyDex. It is known to others. The match in Sector 8 is a passed test of the method on that object.

**C25 is in a second sector.** S46 1-2, S/N 8.2, V 22.6, in the box of `open/sectors.json`. One orbit with S47: chance 0.93, r 6.3 au, a 14 au, i 10.9 degrees. Listed asteroids are within 3 pixels for 3 of 652 hours. Doubts: TESS only, two months; 2 of 300 moved clouds were as high (not looked into); not repeated with a second program.

**C68 and C74, blind lists.** The survey's own peak lists (S/N 6.5 and more) of S23 1-2 and 1-3 hold no peak within 6 pixels of an orbit of C68 (about 57% of its region), and S10 1-1 none for C74 (90%). No new frames were loaded for these two. At V 22.6 such a list is not complete, so this says little for C74.

**C25 in S45 2-2** (box pushed after S46 was found): S/N 4.8 at the predicted place, under the limit of 6, higher than all 600 moved bundles, brightness as expected. Counted as not passed. One orbit through S45, S46 and S47 has a chance of 0.87.

**How F3 "wide" was used.** The rule says: wider than 1.6 stars in either axis. At S/N 5 to 9 single planted stars can look wider than that by noise alone. So F3 is given here only if the same axis is also wider than 95% of the planted copies. Without this addition C6 (1.74, copies 1.83), C51 (1.88, copies 7.3) and C65 (2.6, copies 3.6) would be F3 too.

**C72** comes back at S/N 13.7 on the reload, but its picture is 2.8 x 2.1 stars wide (95% of copies under 1.5 and 1.2), and S43 2-2 shows only S/N 4.1 where all 24 copies of its flux gave more. F3 by the rule. A spread-out moving source such as a comet is not excluded by F3.

**C13** in S42 3-1: S/N 0.8, lower than all 48 planted copies (V 22.5 and 23.0). No F2, because the copies did not reach S/N 5.

**C35 is in a second sector.** S58 1-2, S/N 10.3 in a box of 7 x 1.4 pixels pushed before loading, three years after S17. The prediction came from the ZTF orbit of this session. The joint chance (1.00) is too kind, because the ZTF orbit entered as eight computed places. No second program has repeated it.

**C70 in S106 1-2**: the region is so large that moved bundles reach S/N 9 in the median (limit 11.3), and no planted copy came over the limit. This search says nothing about C70. 150,000 orbits were used instead of the 300,000 written in the rule, because of memory.

**C75 in S106 1-2**: best S/N 5.6, limit 9.2, no planted copy over the limit. It says nothing about C75 (149,900 orbits).

**Not reloaded, for lack of time:** C7 C9 C12 C13 C17 C18 C25 C28 C34 C36 C37 C47 C48 C49 C50 C53 C54 C55 C56 C63 C66 C69 C73 C76 C77 C78 C79 C80.

**C35 in S85 1-1** (box pushed before loading): not seen, S/N 2.5, 27% of moved bundles as high. The noise is high there: of 30 copies of the expected V 22.6 only one reached S/N 5 and eight were as low as this. The miss says little. In S58 no listed asteroid comes within 3 pixels of the path; copies of V 22.4 reached S/N 5 in 25 of 30 cases.

**C42**: S/N 0.8 on the reload, 95% of copies over 7.7: F4, false.
