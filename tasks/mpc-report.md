# Positions for reports to the Minor Planet Center (MPC)

*Written 24 December 2026 by the assistant session. The owner asked for reports on every object rated "high" in `FINDINGS.md`. This task only prepares them.* **Submit nothing, contact nobody, and do not use the MPC's submission or test pages.** The assistant session shows the final files to the owner, who decides.

## Which objects

Rated "high", seen in single images from the ground, not yet reported: **A2, A5, A11, A13, A14, A19, A24, A27, A32.** Left out: A1 (already sent), A3 (no single image shows it), A4, A16, A21, A29 (rated lower), A6, A7, A12, A17, A26, A28 (already measured by others).

| Session, branch | Objects | Where the places are now |
|---|---|---|
| `mpc-1` | A2, A13, A14 | `archive-hunt`: `results/followup/s0017_1_3_955_1606_single_nights.md`, `results/archive/s17_*`; `identity-2`: `IDENTITY-2.md`, `identity2/RULES-A13-SINGLE.md`, `identity2/results/A13_*`; `lead`: `results/followup/n1.md`, `n1_orbit.json`, `results/records/review_n1/` |
| `mpc-2` | A5, A11, A24 | `fable-followup`: `results/followup/s0007_1_4_784_1742.md` and `_F.json`; `survey-e`: `results/followup/s0018_867_1974.md`; `survey-m`: `results/followup/m_pairA.md`, `m_pairA_orbit.json`; `lead`: `results/followup/a24_review.md` |
| `mpc-3` | A19, A27, A32 | `survey-e`: `results/followup/s0009_313_693.md`, `review_e2.md`, `s0037_1216_995.md`; `survey-c`: `results/followup/s0003_1_1_2023_1984_ground.md`, `_review.md`, `_orbit.json`; `main`: `assistant/reviews-by-gpt/cloud-a32.md`, `cloud-a27*`, `check_a32_later.py` |

Read also `results/OBJECTS.md` on `lead` and the newer rows of `FINDINGS.md` on `main`. The model for all of this is A1: `assistant/report/signal3_positions.psv` on `main`, `results/followup/peak3_final.md` and `results/followup/peak3_mpc_draft/make_report.py` on `lead`.

## What the MPC checks (its pages, read 24 December 2026)

There must be a real source at the reported time and place in a public archive image; the time must be the **UTC middle of the exposure**, and a start time is rejected; the place must lie inside the image; the source must not be there on other nights; the object must not be a known one; one orbit must fit all positions, with little chance that they were grouped by accident.

## Steps for each object

1. **List every exposure** in which the object was claimed, with archive name, station and claimed place. Single exposures only: sums of images and season means are not reported. DECam is W84. For another telescope take the code from the MPC's own list of observatory codes and quote the line; if the code or the archive is in doubt, leave the images out and say so.
2. **Rule first.** Push the rule before measuring: S/N at least 5 in the single image, star-like width, nothing at that sky place on at least two other nights of similar depth, no blend, no chip edge, no cosmic ray.
3. **Measure again from the archive image**, not from the old notes. Tie each image to Gaia DR3 stars with their proper motions carried to the date, at least 15 stars; report the star count and scatter. Fit the source with the star shape of that chip. Error per axis: centroid error, tie error and any floor you add, each named.
4. **Second code.** A subagent that has not seen your numbers writes its own code and measures the same images. Give both results. More than 0.1 arcsec or 2 sigma apart: find the reason, do not average it away.
5. **Time.** Take the middle of the exposure from the archive's own field for it and check it against start plus half the exposure plus the shutter's travel. Then measure at least one known asteroid in the same exposure, or on another chip of it, against JPL Horizons. State how large a time error that test would have shown.
6. **Brightness** only where stars of the same image give it against Pan-STARRS DR2 in the same band (g, r, i, z). Otherwise leave it empty. Never convert a VR or narrow-band value into another band.
7. **Orbit.** Fit the reported positions alone, without TESS, with the Sun and the planets and light time. Give residuals per position, the rms, the elements (heliocentric, with epoch), the arc, H, and the places when each night is left out in turn. Then add TESS and say whether it agrees. Repeat a known object of similar distance first.
8. **Positions that fail** are listed with the reason. Never drop one only because it spoils the fit: say it and let the reader see it.
9. **Known object?** Today's MPC orbit file and daily update, the file of isolated tracklets (by position and motion, not by name), JPL's service at each reported time, SkyBoT, and the public SkyDex and OrbitSift lists. Test each check on one known object. If isolated tracklets of others fit the orbit, the object is already measured by others: say so on top and mark it **do not report as unknown**.
10. **Verdict** per object: ready, ready with a named doubt, or not ready. "Not ready" is a good answer.

## Files

On your branch, folder `mpc/`:

- `mpc/RULES.md`, pushed before the measurements.
- `mpc/<object>.json`: `object`, `trkSub`, `orbit` (elements, epoch, scale, rms), `positions` (a list, each with `image`, `stn`, `utc_mid` to the millisecond, `ra_deg` and `dec_deg` to 7 decimals, `rms_ra`, `rms_dec` in arcsec, `sn`, `mag`, `mag_err`, `band`, `exptime_s`, `program`, `expnum`, `n_gaia`, `code2_dra`, `code2_ddec`, `res_ra`, `res_dec`), `excluded` (a list with `image` and `reason`).
- `mpc/<object>.md`: at most 60 lines in plain words, verdict first, with every doubt.
- `mpc/<object>_<station>.psv`: a draft in the form of `signal3_positions.psv`, one file per station, checked with the MPC's official ADES tools offline. Names of submitter and measurer stay `[submitter]`. Temporary names: TMOA02, TMOA05, TMOA11, TMOA13, TMOA14, TMOA19, TMOA24, TMOA27, TMOA32.

Words: never "new", "discovery" or "first". No astronomer has checked anything. Put no personal detail of the owner in any file or request. Public archives at a low rate, with a pause after a 503; never get around a blocked host. If something cannot be done, say so and why.

## Second measurement by GPT-6.3 Astra

Astra measures the same exposures with its own code, without opening the `mpc-*` branches, and gives its table in the chat: object, image, UTC middle, RA, Dec, error, S/N, magnitude, number of Gaia stars. The assistant session compares the two.
