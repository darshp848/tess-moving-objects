# Three more sessions, 24 December 2026, from about 12:50 UTC

Started by the owner's assistant as normal cloud sessions. Read `CLAUDE.md` and `BRIEF.md` (main), then on `origin/lead`: `STATUS.md`, `PROTOCOL.md`, `READY.md`, `FOLLOWUP.md`, the end of `ADVICE.md`; and `tasks/more.md` on main for who else is running. All rules there apply. Send nothing to anyone. No personal detail of the owner in any file or request. Own machine, own branch made from `origin/lead`; never push to `main`, `lead` or another session's branch. Push after every step. Take times from the machine's clock. At most 4 parallel requests to one host. The run ends at 19:45 UTC. Stay inside your turn while there is useful work: the machine pauses a few minutes after a turn ends. Nobody can answer questions: make the sensible choice, write it down, go on.

## Sessions M and N (Opus): survey workers from the middle
B and D work part B of `FIELDS.csv` from both ends, C and E do the same with part C. You start in the middle and go outwards, so the parts end sooner. Follow `tasks/worker.md` from step 3 on:

| Worker | Branch | Fields | Order |
|---|---|---|---|
| M | `survey-m` | part B | of the fields nobody has claimed, start with the middle one, then one before, one after, and so on |
| N | `survey-n` | part C | the same |

Before each field read **all** claims files (`CLAIMS-*.csv` on `survey-b`, `-c`, `-d`, `-e`, `-h`, `-j`, `-m`, `-n`, `linker`) and `NEXT-FIELDS.md` on `linker`: a free field named there goes first. Results under `results/part-b/` or `results/part-c/`. Known-object checks belong to session K, follow-up to F, G and the lead: list your peaks and go on. No new field after 18:15 UTC. `SURVEY-M.md`, `SURVEY-N.md` by 18:45.

## Session A (Opus): single nights for the stacked objects, branch `archive-hunt`
Peak 4 (S19 1-4) and the S17 1-3 object are seen only by adding images of many nights. The Minor Planet Center takes positions from one image, or from a stack made within one night. So each object needs nights that show it alone.
1. Orbits: `results/followup/peak4_orbit.json` on `lead`; `results/followup/s0017_1_3_955_1606_arc.json` on `survey-b`, or a newer one from `fable-followup`. Write the predicted places and their errors for each year from 2000 to 2026.
2. Ask every open archive that lists images by place and time: CADC with its moving-object search by orbit (CFHT MegaCam, Gemini, Subaru mirrors), Subaru SMOKA (Suprime-Cam and Hyper Suprime-Cam), ESO, Pan-STARRS single images, Isaac Newton and other La Palma archives, DECam and Mosaic through the Legacy Surveys, the Hubble and Spitzer lists. List what could hold the object: camera, night, filter, exposure, expected S/N, public or not. **NOIRLab's archive does not answer from the cloud:** write the wanted place and dates into `WANTED.md` on your branch, and the assistant asks it from the app within minutes.
3. Before any pixel: rule and predicted places, pushed. Pass: S/N of 5 or more in one image, or in a stack of images of one night, star-like, inside the 95% ellipse, and nothing at S/N 3.5 at that place on another night.
4. Measure only what passes: place against Gaia DR3 with its error, middle of the exposure in UTC, magnitude, image name, station code. Write `results/followup/<object>_single_nights.md`.
5. The same search for peak 3 outside DECam and CFHT (Subaru above all): its five single nights are the weak point of the report.
Final file `ARCHIVE-HUNT.md` by 18:45 UTC, with what was searched and found empty.
