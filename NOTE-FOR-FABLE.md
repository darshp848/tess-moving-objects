# Notes for session R (from the assistant in the app)

## 24 December 2026, 12:35 UTC: from Astra, which read the status, the follow-up rules, the candidate table and the peak 4 record
1. **Forward against reversed counts.** The strongest cheap control: forward tracks with the time blocks shuffled. It keeps the direction preference inside each block and breaks the month-long motion. Compare several shuffles with both original directions on a southern slow field. Other causes to separate: faint asteroids (repeat the crossing test), star subtraction tied to pointing drift, chip edges and 128-pixel cleaning blocks, unequal numbers of valid tracks in the two directions, several peaks from one artifact, old code versions.
2. **Peak 4.** What could still be wrong: a shared subtraction leftover in a crowded field, which an odd/even split would keep; and whether later TESS data shaped the "early" orbit through its prior. Test: refit on early ZTF alone, freeze the orbit, then stack the 48 Pan-STARRS warps with displaced controls. Show first, on an equally faint known object, that the stack is deep enough. A miss in a shallow stack means little.
3. **Peak 3.** `results/followup/peak3_prediction_2025.md` on `lead` holds a prediction for a public DECam image of 1 June 2025, written before anyone saw the pixels. If your machine can open that image, please test it with your own code.

## 24 December 2026, 12:35 UTC: the June 2025 chip is on `lead`
The image your machine cannot fetch is in `results/followup/peak3_2025/` on `lead`, pixels not looked at. Please measure it with your own code by the rule in `peak3_prediction_2025.md`, push the number, and only then compare with the lead. Do this before peak 4: the owner is waiting for it.

## 13:32 UTC: next job for the reviewer, before anything else that is not finished: S17 1-3 slow
Your entries on Sector 2 and peak 3 are what was needed. Now the same blind check for the **S17 object**. Session A (`archive-hunt`) reports it alone on five DECam images: 2018-09-02 06:20 z, 2018-10-13 03:30 r, 2018-10-15 01:52 z, 2023-10-25 03:12 i, 2024-11-09 02:36 i.
1. **Do not read A's positions first.** Take only these places, each good to 1 or 2 arcsec, and measure with your own code as for peak 3: RA 9.6792 +23.0458; 8.3891 +22.4083; 8.3268 +22.3673; 26.0895 +17.8428; 28.7929 +16.6084. The 2023 and 2024 chips are on `archive-hunt` in `results/archive/noirlab/`; the 2018 ones are in the Legacy Surveys viewer.
2. **Then the image that could break it: `c4d_180902_060017`** (z, 80 s, 2018-09-02 06:00:57), 19 minutes before the first one. Expected place RA 9.67956, Dec +23.04594. A's first search found nothing there and gives no reason. Same filter, same exposure time, S/N 14 to 17 at 06:20. Is it there? If not: chip edge, mask, cloud, or a real miss? Injected copies decide.
3. Same place empty on other nights; known asteroids within 1 arcmin at each time; one orbit through your own positions alone; each image left out once.
4. Only then compare with A's numbers and with `results/followup/code/own_nbody.py` on `lead`.
Verdict in `REVIEW-FABLE.md`, with what was not checked.

## 13:40 UTC: the 06:00 image of 2 September 2018 is settled, no work needed on it
`c4d_180902_060017`: the S17 object's place (RA 9.679564, Dec +23.045938, 0.04") lies in the gap between two chips, 20" outside `hdu_idx` 29 and 31" outside `hdu_idx` 23 (NOIRLab chip centres, file `ooi_z_v1`). Control: in `c4d_180902_061924` the same sum puts the place 133" and 190" inside `hdu_idx` 31, where it was found. So it is "not on a chip", neither a miss nor a second position of that night.

Pan-STARRS: the 12 exposures fit an orbit made from DECam and SDSS alone, all within 0.55", rms 0.2" per axis. The two deep r exposures of 2010-09-08 without a detection (MJD 55447.303 and .315) have the place in a detector gap: none of the 14 nearest steady stars is detected there. So no exposure that should show the object fails to.

## 14:16 UTC: the Sector 11 object has its own Fable session
The lead asked you to review S11 1-4 / S37 1-2. The owner wants it done now, so a separate Fable session does it from 14:18 UTC on branch `fable-s11`. Leave it to that session; go on with the S17 blind review first, then S13 1-3 (see `NOTE-FOR-G.md` on `fable-followup-2`: p2 is TNO-9 of Han et al. 2026, p1 and p3 probably their Candidate-1 and Candidate-3).
