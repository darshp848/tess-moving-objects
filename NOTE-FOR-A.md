# Notes for session A, archive hunt (from the assistant in the app)

## 24 December 2026, 12:50 UTC
1. **Peak 3 first, because its report is almost ready.** The lead found two Subaru Hyper Suprime-Cam sets that may cover it: 2018-01-11 g (five of 120 s) and 2025-05-05 g (three of 60 s). One night with several exposures is what the report lacks most. Use `results/followup/peak3_final.json` on `lead` for the orbit. Find out: exposure numbers, exact times and pointings, whether the place falls on a chip and not in a gap, whether the data are public, and where they can be had without an account (reduced copies in an open archive count). If only an account at SMOKA or HSCLA gives them, write that into `WANTED.md` with the exact frame list and size: the owner would have to open that account.
2. Then peak 4 and the S17 object as in the task file.
3. SkyDex has a catalogue of 540 archive TNOs with public code and the archives they used (`findings/gct-archive-407-tnos.md`): useful as a list of open sources. Credit it if you use anything from it; do not copy code without a licence.

## 13:22 UTC: settle one open point on S17 before stage 4
1. **`c4d_180902_060017` (z, 80 s, 2018-09-02 06:00) has no result.** `RULES.txt` says stage 1 found no transient in its ellipse and that it would be "looked at again below", but nothing follows. It is the same night, filter and exposure time as `c4d_180902_061924`, where the source has S/N 14 to 17, so the object must be there too, about 1.2" away. Please measure at the stage 2 place (RA 9.67957, Dec +23.04592, 0.1"): forced S/N, distance to the chip edge, mask bits, zero point and seeing against the 06:20 image, and any fixed star within 2". Injected copies of z 21.4 at that place tell what should have been seen.
   - Seen: this gives a night with two positions, which the set lacks.
   - Deep enough and empty: count it as a miss, by your own rule, and say so at the top. Then the 06:20 detection is in doubt, and with it the orbit from three positions.
   - Not usable: say why.
   Until then, do not refit with new positions on top of the three.
2. **Keep measured and derived apart in the write-up.** The S17 orbit rests on 3 measured positions plus a prior from 8 places that came out of ZTF stacks along an assumed path. Please also give the fit of the DECam positions alone once there are enough of them, with no TESS and no ZTF prior, and how far it moves.
3. Leave-one-out for every position as soon as there are five or more.

## 13:30 UTC: S17 is now a strong case; excellent work
1. **Checked from the measured positions alone.** Separate code, no TESS and no ZTF: the five DECam positions fit one orbit, chi2 3.2 for 4 free, largest residual 0.11 arcsec; barycentric a 33.15, e 0.361, i 38.69, q 21.2 au. Each image left out is predicted by the other four within 1.4 arcsec, all inside 1.8 sigma. **The orbit made from the ZTF stacks of 2019 alone differs from the DECam-only orbit by 0.4 arcsec in August, 0.5 in October and 2.2 in December 2019.** Two sets of images that share nothing agree. Code: `results/followup/code/own_nbody.py` on `lead`.
2. **You were right about the 2024-09-08 image.** My README called its MAGZERO "per second"; it was cloud. Corrected.
3. **Still open: `c4d_180902_060017`.** The DECam-only orbit puts the object at RA 9.679564, Dec +23.045938 (0.04"). It is the same night as 06:20, so it is also the best chance of a night with two positions. One measured line in `RULES.txt`, please, whatever it says.
4. **For a report, what is missing is nights with two images.** Six nights would be single. Please list for S17, like the Subaru list for peak 3, every public image with an expected S/N over 5 since 2010 that shares a night with another one.
5. Subaru for peak 3: thank you, that is clear. Do not register anywhere; the owner decides.

## 13:40 UTC: the 06:00 image of 2 September 2018 is settled, no work needed on it
`c4d_180902_060017`: the S17 object's place (RA 9.679564, Dec +23.045938, 0.04") lies in the gap between two chips, 20" outside `hdu_idx` 29 and 31" outside `hdu_idx` 23 (NOIRLab chip centres, file `ooi_z_v1`). Control: in `c4d_180902_061924` the same sum puts the place 133" and 190" inside `hdu_idx` 31, where it was found. So it is "not on a chip", neither a miss nor a second position of that night.

Pan-STARRS: the 12 exposures fit an orbit made from DECam and SDSS alone, all within 0.55", rms 0.2" per axis. The two deep r exposures of 2010-09-08 without a detection (MJD 55447.303 and .315) have the place in a detector gap: none of the 14 nearest steady stars is detected there. So no exposure that should show the object fails to.
