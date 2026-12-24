# Brief: search TESS for undiscovered Centaurs, 6 to 18 pixels per day

Written 24 December 2026. Work window: 12 hours, ending 24 December 2026 19:45 UTC.

## What was done before (9 to 13 December 2026, Codex with Claude)
| Work | Outcome |
|---|---|
| Nine small TESS cutout fields, 2.2 sq deg | Makemake recovered, nothing new |
| Two full CCDs: Sector 23 and Sector 19, camera 1 CCD 2, 269 sq deg | Makemake recovered at S/N 19.6 in unused frames. Five other tracks failed the follow-up (best 1.9) |
| HIP 65 A b transit duration, 232 transits, 11 sectors | No clear change. Closed |
| WASP-105 extra dip, WASP-4 b, Kepler-9, scheduling pilot | Closed or withdrawn |

Code and small results are in `prior/`. `prior/full/index.html` is the last report.

Known weaknesses of that search:
- It used one frame in six, so it lost roughly a magnitude. Use every good frame, averaged into time bins.
- Star subtraction was a running median plus filters. Residual starlight gave as many reversed peaks (986) as forward ones (992).
- Injections were added after filtering, so they measured the stacker only.
- It searched 1 to 6 pixels per day only. It ran on a GPU, which this machine lacks.
- The "missed" known object 2007 FO51 is V = 22.8. That is far below the depth TESS reaches in one sector (about 21.6), so the miss was expected and is not a useful test.

## Why this target
- Han et al. 2026 (arXiv:2611.18452, MIT) searched 572 CCD fields in 95 sectors at 1 to 6 pixels per day, mostly within 30 deg of the ecliptic. 50% recovery at V = 21.6. Eleven new TNOs, eight candidates without ground confirmation. No candidate positions are published, only sector, camera and CCD.
- Others are working the same slow range: Rice & Laughlin 2020 (2010.13791); Zenodo 25060485 (ecliptic latitude 41 to 54 deg, null); 25174859 (Walton, open code); 25508279 (Sharma); 25064068, 25084997 and 25420941 (Stasiulis, DTN0001 to DTN0003); Koblischke (anthropic.com/research/new-dwarf-planet-hidden-in-public-data).
- **Corrected 24 December, 17:01 UTC (the first wording, "no published blind TESS stack search at 6 to 18 pixels per day", was wrong):** we found no published wide-area blind TESS search below the single-image limit that reports how complete it is at 6 to 18 pixels per day. Nguyen et al. 2024 included these speeds on one chip; Powell et al. 2026 ran a neural network without a set speed limit on Sectors 1 to 26. Near opposition that is about 22 au down to 7 au: Centaurs. Checked on 24 December 2026 with arXiv/alphaXiv, Google Scholar, Zenodo and web search; ADS showed a human check and was not searched. Treat this as unproven until the literature agent has tried to break it.
- Range edges: Jupiter Trojans near opposition move about 20 pixels per day, so the window is fairly clean, but main-belt asteroids near their stationary points and Hildas can enter it. Check rates by calculation for each field.
- The best odds are where ground surveys are weakest: crowded Milky Way fields and declinations above about +30 deg, which Rubin does not reach.

## Goals, in order
1. **Main:** a characterised blind search at 6 to 18 pixels per day over as many CCD-sectors as time allows, with measured completeness by magnitude and speed. A clean null result with a real limit counts as success.
2. **Second, from the same cleaned cubes:** also search 1 to 6 pixels per day. This gives an independent test of two MIT candidates in fields that are cheap to load: Candidate-5 (Sector 2 cam 1 CCD 1, Sector 29 cam 1 CCD 1; V 22.2, r 36.9 au) and Candidate-6 (Sector 6 cam 1 CCD 3, Sector 45 cam 2 CCD 4; V 21.8, r 52.1 au). It may also catch objects MIT missed, as DTN0002 shows.
3. **Follow-up:** link tracks between sectors, then look in ground archives (ZTF, Pan-STARRS1, NOIRLab DECam, CFHT, SkyMapper) at predicted positions.

## Data
- SPOC calibrated frames: `https://stpubdata.s3.amazonaws.com/tess/public/ffi/s0019/2019/331/1-1/...-s_ffic.fits`, open, no login. List with `?list-type=2&prefix=`. The first 18 MB of each file holds the calibrated image and header (HTTP Range), see `prior/full/fetch.py`.
- Approximate download per CCD-sector: 21 GB for Sectors 1 to 26 (30 min frames), 63 GB for 27 to 55 (10 min), 200 GB from 56 (200 s). Start with Sectors 1 to 26.
- `*.amazonaws.com` is open under the default network setting. Test every other host at the start: mast.stsci.edu, ssd.jpl.nasa.gov, ssd-api.jpl.nasa.gov, minorplanetcenter.net, ssp.imcce.fr, irsa.ipac.caltech.edu, gea.esac.esa.int, vizier.cds.unistra.fr, astroarchive.noirlab.edu, datalab.noirlab.edu, zenodo.org, arxiv.org. The ZTF and Pan-STARRS1 archives also have S3 buckets; look for them if the web services are blocked.

## Method notes
- Bins of about 1 h for the fast range (0.75 pixel at 18 pixels per day), 3 h for the slow range.
- Subtract stars with a model or template that cannot absorb a moving source. Compare at least two methods by injection on one crowded and one sparse CCD, then fix one. Starting points: the "donut" template (Alexandersen, Holman & Payne 2026, PSJ 7, 192, doi 10.3847/PSJ/ae8a4d), TGLC star models (Han & Brandt 2023), principal components from pixels off the track.
- Use the real TESS position, not Earth's centre, if it matters at these distances. Show the size of the effect.
- Geometry per tile of 256 pixels or smaller. Interpolate or refine to sub-pixel shifts.
- CPU search: compiled C or numba, integer data, and a two-level sum (short segments first, then combinations) to cut the work about tenfold. Prove it gives the same answer as a direct sum on one tile.
- Normalise S/N locally. Bright stars, crosstalk ghosts, scattered light and detector-row repeats are the known false-alarm sources.

## Gates
- **G0 Machine and network.** Download speed, host table, disk plan, time per CCD-sector. Written in `STATUS.md` within the first hour.
- **G1 Known answers, blind.** Full pipeline, coordinates not used:
  - Makemake, Sector 23 cam 1 CCD 2
  - TESS TNO-5, Sector 19 cam 1 CCD 1 (published S/N 13.9) and TESS TNO-2, Sector 19 cam 1 CCD 4 (10.3)
  - Fast range: Centaur (54598) Bienor, Sector 19 cam 1 CCD 2, about 9.5 pixels per day. JPL track in `prior/full/known/54598.json`
- **G2 Injections.** 50% recovery magnitude as a function of speed, one crowded and one sparse CCD.
- **G3 False alarms.** Reversed-track counts, threshold fixed in `PROTOCOL.md`.
- **G4 Fable review.** A Fable subagent that did not write the code tries to break the pipeline and the protocol. Fix what it finds, then write `READY.md` naming the exact commit and command that workers must run, and push.
- **G5 Survey.** Fields from `FIELDS.csv` in the order fixed there.
- **G6 Candidates.** Known-object check, second sector, ground archives, then a second Fable review of every survivor.

If G1 or G2 cannot be passed by about 14:00 UTC, stop building, and write up what failed and why.

## Agents
Use subagents freely on the cloud machine, without asking: Opus for building, analysis and vetting, Fable for the two reviews and hard calls, a cheaper model for lookups. They share 4 cores and one disk, so only one heavy computation at a time.

Start a literature agent at once. It should use every route that works (web search, arXiv/alphaXiv, Scite, Consensus, Zenodo, Google Scholar, MPC pages), try to find a prior TESS search faster than 6 pixels per day, read the papers named above, and write `LITERATURE.md` with what each one covered: rates, latitudes, sectors, depth.

## Finish
By 19:45 UTC push `REPORT.md` (under 1500 words): answer first, what was searched, completeness, counts forward and reversed, each candidate with its checks, limits, next step. Keep `STATUS.md` current throughout: time, gate, last result, next step, problems.
