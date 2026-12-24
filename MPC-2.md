# Positions of A5, A11 and A24 for reports to the Minor Planet Center

Session mpc-2, 24 December 2026, 21:44 UTC. Task: `tasks/mpc-report.md` (branch `main`). **Nothing was sent to anyone, not even to a test page. No astronomer has checked any of this;** AI programs did all of the work. The owner decides what is reported.

**Answer: A5 and A24 are ready. A11 is ready with a named doubt.** No match with a known object was found on 24 December 2026 in the lists we could read. Others may still have these objects.

| | Verdict | Positions, nights | Arc | rms of the orbit | Largest difference between the two codes |
|---|---|---|---|---|---|
| **A5** (TMOA05) | ready | 14 on 8 nights | March 2016 to January 2023 | 0.062" | 0.017" (c4d_200131_040201, c4d_230123_064701) |
| **A11** (TMOA11) | ready with a named doubt | 7 on 4 nights | August 2014 to November 2018 | 0.057" | 0.020" (c4d_181104_043623) |
| **A24** (TMOA24) | ready | 29 on 17 nights | July 2014 to July 2023 | 0.058" | 0.039" (c4d_140718_041152) |

The rms is per axis. All positions are single exposures of the Dark Energy Camera, station W84. All other telescopes gave only sums of images, which are not reported.

| Orbit from these positions alone, around the Sun | a (au) | e | i (deg) | q (au) | Epoch (JD TDB) |
|---|---|---|---|---|---|
| A5 | 47.612 ± 0.001 | 0.0660 | 30.859 | 44.47 | 2458503.63 |
| A11 | 54.07 ± 0.23 | 0.351 ± 0.004 | 16.882 | 35.07 ± 0.08 | 2458395.5 |
| A24, a Centaur | 22.2096 ± 0.0003 | 0.3309 | 30.130 | 14.859 | 2458339.5 |

TESS is not in these fits. The orbits pass the TESS places they were compared with, within a third of a TESS pixel (21").

## Doubts
**A11, the named doubt.** Six of its seven positions lie within 33 days of 2018. The seventh, of 2014, stands alone. The ground positions cannot show that it is the same body: if that place is moved by 4", the fit is as good. An orbit from other telescopes (ZTF and Mt Lemmon, 2019 to 2024, joined with the 2018 positions) foretells the 2014 place within 0.2", but it rests on sums of images that are not reported. Someone who sees only the seven positions could rightly ask for more. A single image from another year would settle it.

**A5.** The two images of 2016 were served only as raw chips, and this session reduced them itself. They have no asteroid test of the time. One faint image (c4d_200131_040201, S/N 6.5) passed the width rule only after an error in the width program was repaired; the repair came after the result was seen. Without either, the orbit and the verdict stay the same.

**A24.** Ten of its 17 nights have one position. Asteroids tested the time on four nights only. Three images pass narrowly. Three others, in g, show the object narrower than stars; they fail and are left out, and we cannot explain it.

**All three.**
- The rules were pushed at 21:04 UTC before any image was opened here, but the earlier sessions' places and S/N had been read.
- The two codes were written apart, and code 1 was locked before code 2 was opened. They use the same images and the same star catalog, so they do not test those.
- The time in the header agrees with itself and with known asteroids within a few seconds, which is under 0.01" for these objects. The archive's own field for the middle was not read: `astroarchive.noirlab.edu` resets connections from this machine.
- 25 positions of A24 and 2 of A5 have no magnitude (no Pan-STARRS stars, or VR images).

## What changed against the earlier notes
- **A5:** the VR images of 2015 and 2016, known before only from a catalog, were opened and show the object (S/N 16 to 29). Those of 8 March 2015 are left out: only one other night could be compared, and the rule asks for two. An orbit fitted without them gives their places within 0.05".
- **A5, 28 January 2023:** S/N 14.6 here and 14.2 in the second code. The 7.1 of an earlier review came from too large a noise estimate at the chip edge.
- **A5, 22 February 2019 and 23 January 2023:** no fixed source at the place. Both nights now pass.
- **A11:** two more exposures of 3 November 2018 found (c4d_181103_040710 and c4d_181103_041058). The image of 2014 fits the joint orbit; its old offset of 4" came from the ZTF orbit. **They are not in the earlier lists, so the measurement by GPT-6.3 Astra may lack them, as it may lack the four VR images of A5.**
- **A24:** 41 exposures measured, 29 pass. c4d_230731_035208 has S/N 6.6 (second code 8.8) and passes.

## Known objects
Checked today: MPC orbit file and daily update, 8.9 million lines of isolated tracklets by place and time, SkyDex, OrbitSift version 6, 3,117 collected orbits, JPL at every night (all distant objects within 1 degree, all comets), SkyBoT within 10 arcmin on every reported night but one, where JPL's full list was used. Each kind of check was tested on a known case. **Not checked:** the MPC's own observation database by place, closed lists, circular texts. Details: `mpc/known/`.

## Files
`mpc/RULES.md`; for each object `mpc/<object>.json`, `.md`, `_W84.psv` (draft, passes the MPC's ADES tools offline) and `.png`; `mpc/code2/` second code; `mpc/code/` programs. `mpc/code/check_files.py` compares json, psv and second code; it found no difference. The names of submitter and measurer are `[submitter]`. The A11 draft has a comment line "DRAFT, not submitted", which must go before any use.
