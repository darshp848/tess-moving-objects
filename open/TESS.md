# TESS checks of the open signals (session open-1)

Written 2026-12-25 03:53 UTC by a program from `open/tess.json`. No astronomer has checked this work. Nothing was sent to anyone. Rules: `open/RULES.md`. Programs: `open/code/tess/`.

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

## 1. Neighbouring sectors (rule F2)
S/N = best sum over 5000 orbits of the cloud. Chance = share of up to 300 clouds moved on the same chip that do as well. Copies = moving stars put into the raw binned frames before cleaning, found at S/N 5 or more within 3 px. "Beat the box" = copies of the same flux that give more than the box does.

| signal | chip | S/N in the box | chance | 95% of moved clouds under | copies, same flux | copies, 0.5 mag fainter | beat the box | known objects found | result |
|---|---|---|---|---|---|---|---|---|---|
| C13 | S42 3-1 | 0.8 | 0.987 | 4.4 | 0/24 (median 3.65) | 0/24 | 24/24 | 5 of 6 | not seen, but no F2: this sector is not deep enough |
| C69 | S43 2-2 | 9.6 | 0.003 | 3.1 | 21/24 (median 6.22) | 2/24 | 0/24 | 6 of 6 | known object GCT0044, used as control |
| C72 | S43 2-2 | 4.1 | 0.036 | 4.0 | 24/24 (median 7.88) | 9/24 | 24/24 | 6 of 6 | not seen, but no F2: this sector is not deep enough |
| C39 | S44 4-2 | 5.8 | 0.003 | 3.9 | 5/24 (median 4.03) | 1/24 | 1/24 | 1 of 4 | light at S/N 5 or more: look closer |
| C40 | S45 2-1 | 2.0 | 0.395 | 3.6 | 2/24 (median 3.26) | 0/24 | 21/24 | 1 of 4 | not seen, but no F2: this sector is not deep enough |
| C45 | S45 2-1 | 0.6 | 0.934 | 4.5 | 0/24 (median 2.38) | 0/24 | 23/24 | 1 of 4 | not seen, but no F2: this sector is not deep enough |
| C51 | S45 2-1 | 2.9 | 0.196 | 3.9 | 2/24 (median 3.71) | 0/24 | 21/24 | 1 of 4 | not seen, but no F2: this sector is not deep enough |
| C52 | S45 2-1 | 2.1 | 0.339 | 3.2 | 0/24 (median 2.5) | 0/24 | 18/24 | 1 of 4 | not seen, but no F2: this sector is not deep enough |
| C62 | S45 2-1 | 3.3 | 0.076 | 3.5 | 1/24 (median 2.42) | 0/24 | 3/24 | 1 of 4 | not seen, but no F2: this sector is not deep enough |
| C64 | S45 2-1 | 0.0 | 0.990 | 3.7 | 1/24 (median 2.5) | 0/24 | 24/24 | 1 of 4 | not seen, but no F2: this sector is not deep enough |
| C65 | S45 2-1 | 2.9 | 0.213 | 3.7 | 0/24 (median 3.48) | 1/24 | 18/24 | 1 of 4 | not seen, but no F2: this sector is not deep enough |
| C39 | S45 2-4 | 3.8 | 0.036 | 3.3 | 16/24 (median 5.21) | 0/24 | 20/24 | 4 of 4 | not seen, but no F2: this sector is not deep enough |
| C25 | S46 1-2 | 8.2 | 0.010 | 3.9 | 11/24 (median 4.86) | 2/24 | 0/24 | 5 of 5 | passes: one orbit with its own sector, chance 0.93 |

Known objects treated the same way (track in the other sector blurred, then cloud, then box):

| chip | object | V | r au | px/day | S/N | chance | miss px | found |
|---|---|---|---|---|---|---|---|---|
| S42 3-1 | (353350) 2010 VA116 | 21.3 | 5.314 | 12.55 | 8.22 | 0.0066 | [0.4, 0.5, 0.3] | yes |
| S42 3-1 | (365918) 2011 WL136 | 21.64 | 5.294 | 12.13 | 7.0 | 0.0233 | [0.4, 0.5, 0.3] | yes |
| S42 3-1 | (589335) 2009 SN412 | 21.7 | 5.039 | 14.55 | 4.67 | 0.0365 | [1.0, 0.5, 0.1] | no |
| S42 3-1 | (602134) 2014 DN119 | 21.83 | 5.298 | 13.02 | 6.99 | 0.0066 | [0.4, 0.7, 0.2] | yes |
| S42 3-1 | (598404) 2008 RC172 | 21.73 | 5.182 | 13.46 | 7.47 | 0.0199 | [0.9, 0.3, 0.5] | yes |
| S42 3-1 | (546527) 2010 VO225 | 20.95 | 5.017 | 14.04 | 13.38 | 0.0033 | [0.4, 0.3, 0.4] | yes |
| S43 2-2 | (432356) 2009 VV110 | 20.53 | 5.11 | 15.76 | 20.42 | 0.0033 | [1.2, 1.0, 0.2] | yes |
| S43 2-2 | (266979) 2010 WC16 | 20.57 | 5.046 | 13.53 | 26.86 | 0.0033 | [0.7, 0.9, 0.4] | yes |
| S43 2-2 | (225624) 2001 BJ39 | 20.59 | 5.267 | 13.95 | 26.99 | 0.0033 | [0.6, 0.9, 0.5] | yes |
| S43 2-2 | (263802) 2008 RG19 | 20.6 | 5.13 | 13.98 | 30.37 | 0.0033 | [0.7, 0.5, 0.2] | yes |
| S43 2-2 | (551304) 2013 AH133 | 20.6 | 5.03 | 12.69 | 23.0 | 0.0033 | [0.4, 0.5, 0.4] | yes |
| S43 2-2 | (219905) 2002 ET140 | 20.63 | 5.032 | 13.2 | 23.02 | 0.0033 | [0.7, 0.4, 0.2] | yes |
| S44 4-2 | 2018 WA21 | 22.34 | 27.247 | 0.43 | 3.2 | 0.4086 | [0.4, 0.2, 0.1] | no |
| S44 4-2 | (685799) 2009 YR26 | 22.09 | 40.237 | 0.13 | 4.75 | 0.0201 | [2.5, 1.3, 0.8] | no |
| S44 4-2 | (33340) 1998 VG44 | 21.36 | 29.712 | 0.33 | 5.36 | 0.0133 | [0.3, 0.2, 0.2] | yes |
| S44 4-2 | 2021 CJ46 | 22.15 | 43.887 | 0.06 | 3.01 | 0.2919 | [27.3, 17.8, 9.6] | no |
| S45 2-1 | (717021) 2016 ND21 | 22.02 | 8.727 | 5.94 | 8.84 | 0.0033 | [0.4, 0.4, 0.3] | yes |
| S45 2-1 | 2021 CK46 | 22.12 | 42.072 | 1.42 | 3.25 | 0.0473 | [0.2, 0.1, 0.0] | no |
| S45 2-1 | 2021 DS15 | 22.39 | 42.854 | 1.44 | 3.95 | 0.0532 | [0.4, 0.3, 0.3] | no |
| S45 2-1 | 2024 AW15 | 22.57 | 31.818 | 1.66 | 4.25 | 0.0166 | [0.7, 0.3, 0.2] | no |
| S45 2-4 | 2018 WA21 | 22.28 | 27.238 | 2.3 | 6.74 | 0.0033 | [0.3, 0.1, 0.2] | yes |
| S45 2-4 | (685799) 2009 YR26 | 22.05 | 40.241 | 1.69 | 7.82 | 0.0033 | [0.3, 0.1, 0.1] | yes |
| S45 2-4 | (33340) 1998 VG44 | 21.31 | 29.718 | 2.09 | 15.62 | 0.0033 | [0.2, 0.0, 0.2] | yes |
| S45 2-4 | 2021 CJ46 | 22.11 | 43.884 | 1.56 | 6.65 | 0.0033 | [0.4, 0.2, 0.2] | yes |
| S46 1-2 | (797068) 2010 XS58 | 22.0 | 17.85 | 5.84 | 8.69 | 0.0033 | [0.7, 0.3, 0.3] | yes |
| S46 1-2 | (523655) 2011 VJ24 | 20.96 | 32.116 | 3.39 | 26.97 | 0.0033 | [0.3, 0.1, 0.2] | yes |
| S46 1-2 | (523745) 2014 TD86 | 21.7 | 43.343 | 2.54 | 12.33 | 0.0033 | [0.5, 0.2, 0.2] | yes |
| S46 1-2 | (523680) 2013 YJ151 | 22.02 | 43.399 | 2.63 | 10.04 | 0.0033 | [0.1, 0.1, 0.2] | yes |
| S46 1-2 | (523744) 2014 TC86 | 22.07 | 41.744 | 2.54 | 7.92 | 0.0033 | [0.2, 0.2, 0.2] | yes |

## 1b. Signals with ground places, followed into another sector
Boxes and rule were pushed before loading: `open/pred/<signal>_tess.md`. "Copies as low" = copies of the expected brightness whose best sum is no higher than that of the signal: a small share speaks against the signal.

| signal | chip | region px | share on chip | best S/N | chance | copies at S/N 5+, expected V | 0.5 mag fainter | copies as low | known objects found | result |
|---|---|---|---|---|---|---|---|---|---|---|
| C25 | S45 2-2 | 5 x 1.5 | 1.00 | 4.8 | 0.002 | 22.86: 2/30 | 23.36: 1/30 | 28/30 | 0 of 0 | light at the predicted place, higher than all moved bundles, but under the limit of 6: not passed |
| C28 | S8 2-4 | 713 x 145.2 | 0.96 | 47.9 | 0.003 | 20.79: 2/30 | 21.29: 0/30 | 30/30 | 2 of 2 | passes the written rule |
| C35 | S58 1-2 | 7 x 1.4 | 1.00 | 10.3 | 0.002 | 22.44: 25/30 | 22.94: 3/30 | 30/30 | 0 of 0 | passes the written rule |
| C35 | S85 1-1 | 16 x 2.3 | 1.00 | 2.5 | 0.273 | 22.59: 1/30 | 23.09: 0/30 | 8/30 | 0 of 0 | not seen; no F2 (copies not found often enough) |
| C56 | S30 1-1 | 428 x 24.7 | 1.00 | 5.0 | 0.073 | 22.69: 0/30 | 23.19: 0/30 | 26/30 | 0 of 0 | not seen; no F2 (copies not found often enough) |
| C76 | S107 1-3 | 0 x 0.0 | 1.00 | 6.3 | 0.002 | 22.58: 16/30 | 23.08: 4/30 | 26/30 | 0 of 0 | passes the written rule |
| C76 | S1 1-3 | 0 x 0.0 | 1.00 | 5.9 | 0.002 | 22.55: 10/30 | 23.05: 1/30 | 27/30 | 0 of 0 | light at the predicted place, higher than all moved bundles, but under the limit of 6: not passed |
| C78 | S70 4-2 | 6 x 0.1 | 1.00 | 0.3 | 0.918 | 22.55: 19/30 | 23.05: 2/30 | 0/30 | 1 of 1 | not seen; no F2 (copies not found often enough) |
| C79 | S94 1-3 | 93 x 5.8 | 1.00 | 3.2 | 0.225 | 22.25: 22/30 | 22.75: 3/30 | 1/30 | 0 of 0 | not seen; no F2 (copies not found often enough) |
| C80 | S94 1-3 | 1238 x 49.2 | 0.85 | 4.7 | 0.160 | 22.25: 5/30 | 22.75: 0/30 | 9/30 | 0 of 0 | not seen; no F2 (copies not found often enough) |

## 1c. Signals without a ground place, large regions
Limit = the larger of 6 and what 1 in 100 moved bundles reach. S/N: coarse search / after following the peak.

| signal | chip | region px | share on good pixels | S/N | limit | chance | copies over the limit, expected V | 0.5 mag fainter | result |
|---|---|---|---|---|---|---|---|---|---|
| C70 | S106 1-2 | 1332 x 187.5 | 0.76 | 6.7 / 6.5 | 11.3 | 0.642 | 22.44: 0/20 | 22.94: 0/20 | not seen |
| C75 | S106 1-2 | 1050 x 137.6 | 0.81 | 5.6 / 5.8 | 9.2 | 0.218 | 22.78: 0/20 | 23.28: 0/20 | not seen |

## 2. First sector loaded again, cleaned in another way (rules F3, F4)
Best path within 2 px of the survey's path. Copies have the survey's V and were put in beside the path. Width: signal over star, long x short axis; in brackets the value that 95% of single copies stay under. Halves: weaker over stronger flux (difference in sigma).

| signal | S/N survey | S/N now | copies 5% / median | copies over 6.5 | empty places, 95% under | width | halves | S/N without bright neighbours | forward / backward orbits | rule |
|---|---|---|---|---|---|---|---|---|---|---|
| C2 | 12.2 | 8.7 | 5.0 / 6.5 | 0.50 | 3.5 | 1.7 x 1.2 (1.7) | 1.00 (0.0) | 8.9 | 8.79 / None | F3 wide (narrowly) |
| C4 | 11.2 | 10.5 | 5.3 / 6.7 | 0.58 | 3.4 | 1.0 x 1.0 (1.8) | 0.94 (0.3) | 10.0 | 10.33 / None | none |
| C5 | 10.9 | 10.3 | 5.0 / 6.7 | 0.58 | 3.2 | 1.0 x 1.1 (2.4) | 0.88 (0.7) | 10.3 | 10.3 / 9.49 | none |
| C6 | 10.3 | 8.4 | 3.0 / 4.4 | 0.00 | 3.0 | 1.7 x 1.4 (1.8) | 0.54 (2.5) | 8.5 | 8.37 / 8.38 | none |
| C10 | 8.6 | 6.5 | 1.0 / 2.6 | 0.00 | 2.2 | 1.2 x 1.1 (7.0) | 0.67 (1.3) | 6.3 | 6.52 / 6.51 | none |
| C15 | 8.3 | 6.9 | 0.9 / 3.3 | 0.00 | 2.5 | 1.1 x 0.8 (6.7) | 0.85 (0.6) | 6.9 | 6.95 / 6.81 | none |
| C16 | 8.3 | -0.0 | 7.2 / 9.1 | 1.00 | 3.0 | 4.3 x 1.2 (1.2) | -1.21 (0.1) | -0.5 | -0.66 / None | F4 |
| C19 | 8.1 | 3.1 | 4.0 / 5.8 | 0.19 | 2.9 | 3.2 x 1.6 (1.5) | 0.94 (0.1) | 3.2 | 2.22 / 2.24 | none |
| C21 | 8.0 | 3.3 | 1.7 / 3.5 | 0.00 | 2.4 | 3.0 x 1.3 (4.9) | 0.28 (1.9) | 3.3 | 3.32 / None | none |
| C24 | 8.9 | 2.5 | 9.2 / 10.4 | 1.00 | 2.7 | 0.8 x 0.5 (1.1) | 0.21 (2.4) | 1.8 | 2.08 / 2.13 | F4 |
| C27 | 8.0 | 5.2 | 3.3 / 5.2 | 0.08 | 3.1 | 4.1 x 2.3 (1.9) | 0.92 (0.2) | 4.9 | 5.41 / None | F3 wide, F3 bright neighbour |
| C33 | 10.2 | 7.2 | 14.6 / 17.7 | 1.00 | 2.8 | 4.3 x 1.0 (1.1) | 0.54 (1.1) | 7.1 | 5.97 / None | F3 wide |
| C35 | 9.6 | 8.0 | 3.8 / 5.0 | 0.08 | 2.5 | 1.3 x 1.1 (2.5) | 0.68 (1.5) | 8.0 | 8.01 / None | none |
| C38 | 9.4 | 6.9 | 2.0 / 3.2 | 0.00 | 3.4 | 1.0 x 0.8 (4.0) | 0.77 (0.9) | 6.9 | 6.96 / 6.93 | none |
| C39 | 9.3 | 8.8 | 4.3 / 5.8 | 0.28 | 3.2 | 1.1 x 1.0 (1.7) | 0.88 (0.5) | 8.1 | 8.85 / None | none |
| C40 | 9.1 | 9.3 | 4.3 / 5.9 | 0.36 | 2.8 | 2.0 x 1.3 (1.8) | 0.55 (2.6) | 9.4 | 9.35 / 9.36 | F3 wide, F5 |
| C41 | 9.1 | 1.8 | 3.9 / 7.2 | 0.64 | 2.7 | 2.1 x 0.7 (2.6) | 0.03 (1.2) | 1.4 | 1.11 / None | none |
| C42 | 8.9 | 0.8 | 7.7 / 9.4 | 1.00 | 3.7 | 1.6 x 0.8 (1.2) | 0.54 (0.1) | 0.7 | None / 0.08 | F4 |
| C44 | 8.8 | 8.7 | 5.1 / 6.9 | 0.61 | 2.7 | 1.2 x 0.8 (2.0) | 0.89 (0.5) | 8.4 | 8.8 / None | none |
| C45 | 8.7 | 6.8 | 4.2 / 5.6 | 0.25 | 3.3 | 2.9 x 1.7 (2.4) | 0.61 (1.7) | 7.0 | 6.86 / None | F3 wide, F5 |
| C46 | 8.7 | 5.8 | 2.9 / 4.7 | 0.11 | 3.6 | 1.1 x 1.1 (1.9) | 0.82 (0.6) | 5.7 | 5.9 / 5.42 | none |
| C51 | 8.3 | 7.0 | 1.2 / 5.2 | 0.03 | 3.7 | 1.9 x 1.0 (7.3) | 0.54 (2.0) | 7.0 | 6.85 / None | F5 |
| C52 | 8.3 | 5.2 | 3.5 / 5.1 | 0.03 | 3.2 | 3.4 x 1.1 (2.8) | 0.56 (1.5) | 5.0 | 5.41 / 5.07 | F3 wide, F5 |
| C57 | 8.2 | 9.2 | 3.6 / 4.9 | 0.08 | 3.2 | 1.3 x 1.0 (2.7) | 0.61 (2.2) | 9.7 | 9.2 / None | none |
| C59 | 8.1 | 4.6 | 2.2 / 4.1 | 0.03 | 3.2 | 1.6 x 0.9 (2.8) | 0.61 (1.1) | 5.2 | 4.59 / None | none |
| C61 | 8.1 | 7.8 | 2.7 / 4.7 | 0.00 | 3.2 | 1.5 x 0.8 (3.6) | 0.71 (1.3) | 7.7 | 7.85 / None | none |
| C62 | 8.1 | 7.2 | 3.4 / 5.0 | 0.08 | 3.5 | 4.2 x 1.6 (3.6) | 0.60 (1.8) | 6.8 | 7.14 / None | F3 wide, F5 |
| C64 | 8.0 | 7.5 | 3.1 / 4.7 | 0.03 | 3.0 | 3.5 x 1.1 (2.6) | 0.72 (1.1) | 7.4 | 7.72 / None | F3 wide, F5 |
| C65 | 8.0 | 6.4 | 3.4 / 4.5 | 0.03 | 3.2 | 2.6 x 1.2 (3.6) | 0.33 (3.2) | 5.7 | 6.37 / 6.38 | F5 |
| C67 | 8.0 | 6.5 | 4.1 / 6.2 | 0.42 | 2.9 | 1.4 x 1.2 (1.6) | 0.51 (2.1) | 6.3 | 6.49 / None | none |
| C68 | 18.8 | 14.6 | 7.5 / 9.5 | 1.00 | 2.6 | 1.0 x 1.0 (1.4) | 0.76 (1.9) | 14.5 | 14.58 / None | none |
| C70 | 11.9 | 6.8 | 3.4 / 5.3 | 0.17 | 3.2 | 1.3 x 1.0 (1.8) | 0.77 (0.8) | 7.0 | 6.73 / None | none |
| C71 | 11.0 | 8.9 | 2.8 / 4.3 | 0.06 | 3.5 | 1.4 x 1.7 (2.6) | 0.54 (2.1) | 8.9 | 9.06 / 9.04 | F3 wide |
| C72 | 11.0 | 13.7 | 7.1 / 8.2 | 0.97 | 3.1 | 2.8 x 2.1 (1.5) | 0.94 (0.5) | 13.7 | 13.73 / 13.63 | F3 wide |
| C74 | 10.1 | 8.7 | 3.1 / 4.1 | 0.00 | 2.6 | 0.9 x 1.1 (3.5) | 0.78 (1.1) | 8.7 | 8.71 / None | none |
| C75 | 9.9 | 6.8 | 2.5 / 4.0 | 0.00 | 2.8 | 1.1 x 1.1 (3.2) | 0.57 (1.9) | 6.7 | 6.93 / None | none |
| K717021 | 16.0 | 13.7 | 7.5 / 9.1 | 1.00 | 2.6 | 1.0 x 1.0 (1.4) | 0.95 (0.3) | 13.2 | 13.73 / None | none |

### 2b. The same path without the hours in which a listed asteroid (V 15 to 24) is within 3 pixels
"Expected" = what a steady source of the measured flux keeps when these hours are left out. Lent light = catalogue light on the path, to be compared with the flux.

| signal | hours cut | S/N now | S/N without | expected | flux e/s | lent light e/s | largest single lender (V, e/s) |
|---|---|---|---|---|---|---|---|
| C2 | 11 | 8.7 | 8.5 | 8.7 | 0.45 | 0.01 | (154963) 2004 TG220 (19.36, 0.01) |
| C4 | 18 | 10.5 | 10.3 | 10.4 | 0.45 | 0.00 | 2023 RF135 (21.77, 0.00) |
| C5 | 37 | 10.3 | 10.1 | 9.9 | 0.35 | 0.02 | (705250) 2008 XF22 (20.99, 0.01) |
| C6 | 24 | 8.4 | 8.1 | 8.2 | 0.50 | 0.02 | 2001 SD364 (20.56, 0.00) |
| C10 | 4 | 6.5 | 6.5 | 6.5 | 0.43 | 0.00 | 2023 TS143 (22.48, 0.00) |
| C15 | 15 | 6.9 | 6.6 | 6.8 | 0.32 | 0.01 | (206707) 2004 BK35 (20.21, 0.01) |
| C16 | 30 | -0.0 | -0.0 | -0.0 | -0.00 | 0.04 | (404994) 2000 QZ186 (19.9, 0.01) |
| C19 | 31 | 3.1 | 2.1 | 3.0 | 0.17 | 0.05 | (338848) 2003 XD26 (19.62, 0.03) |
| C21 | 13 | 3.3 | 3.1 | 3.2 | 0.18 | 0.02 | (109597) 2001 QU281 (19.33, 0.01) |
| C27 | 38 | 5.2 | 3.9 | 5.0 | 0.24 | 0.08 | (155716) 2000 QE196 (18.49, 0.04) |
| C33 | 16 | 7.2 | 6.8 | 7.0 | 0.47 | 0.01 | (241394) 2008 SN309 (20.39, 0.01) |
| C38 | 6 | 6.9 | 7.0 | 6.9 | 0.31 | 0.00 | 2013 GN168 (22.89, 0.00) |
| C39 | 30 | 8.8 | 8.4 | 8.5 | 0.29 | 0.04 | (170089) 2002 XR35 (19.4, 0.02) |
| C40 | 179 | 9.3 | 2.1 | 7.5 | 0.31 | 0.34 | (235307) 2003 UX112 (20.44, 0.18) |
| C41 | 9 | 1.8 | 1.5 | 1.8 | 0.19 | 0.01 | (248142) 2004 TH60 (19.97, 0.01) |
| C42 | 2 | 0.8 | 0.7 | 0.8 | 0.09 | 0.00 | (620932) 2006 UW240 (19.83, 0.00) |
| C44 | 2 | 8.7 | 8.7 | 8.7 | 0.26 | 0.00 | (301704) 2010 GW28 (21.27, 0.00) |
| C45 | 68 | 6.8 | 2.0 | 6.3 | 0.30 | 0.19 | (319423) 2006 HN86 (18.73, 0.09) |
| C46 | 22 | 5.8 | 4.7 | 5.7 | 0.25 | 0.04 | (233601) 2007 RT210 (19.49, 0.04) |
| C51 | 126 | 7.0 | 2.4 | 6.1 | 0.30 | 0.25 | (474512) 2003 UF125 (20.28, 0.14) |
| C52 | 100 | 5.2 | 1.7 | 4.7 | 0.21 | 0.12 | (123664) 2000 YC79 (19.32, 0.08) |
| C57 | 10 | 9.2 | 9.1 | 9.2 | 0.21 | 0.01 | (524302) 2001 UW136 (19.29, 0.01) |
| C59 | 24 | 4.6 | 2.5 | 4.4 | 0.47 | 0.26 | (30594) 2001 QD30 (16.5, 0.18) |
| C61 | 13 | 7.8 | 7.3 | 7.7 | 0.27 | 0.02 | (386555) 2009 DJ53 (19.77, 0.02) |
| C62 | 144 | 7.2 | 1.3 | 6.2 | 0.25 | 0.26 | (235307) 2003 UX112 (20.44, 0.18) |
| C64 | 89 | 7.5 | 2.4 | 6.8 | 0.31 | 0.23 | (59142) 1998 XD62 (19.45, 0.12) |
| C65 | 136 | 6.4 | 1.8 | 5.6 | 0.25 | 0.28 | (238900) 2005 YT163 (20.26, 0.12) |
| C67 | 5 | 6.5 | 5.8 | 6.5 | 0.20 | 0.04 | (197568) 2004 GM15 (18.4, 0.04) |
| C68 | 4 | 14.6 | 14.6 | 14.6 | 0.70 | 0.00 | 2010 BQ125 (21.01, 0.00) |
| C71 | 18 | 8.9 | 7.5 | 8.7 | 0.48 | 0.05 | (149137) 2002 ER86 (19.2, 0.03) |
| C72 | 37 | 13.7 | 11.9 | 13.2 | 0.47 | 0.04 | (258916) 2002 RC17 (19.37, 0.02) |
| C74 | 8 | 8.7 | 8.6 | 8.6 | 0.33 | 0.01 | 2021 GS5 (19.13, 0.01) |
| C75 | 6 | 6.8 | 6.4 | 6.8 | 0.30 | 0.03 | (154871) 2004 RZ105 (19.21, 0.03) |
| K717021 | 606 | 13.7 | -9.0 | 0.0 | 0.48 | 0.52 | (717021) 2016 ND21 (21.86, 0.49) |
