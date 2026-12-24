# Task: Gaia search for Centaurs, 5.5 to 30 au (ends 24 December 2026, 19:45 UTC)

The owner asked: what about open data from Gaia? This is a second, separate search beside the TESS one. Read `CLAUDE.md` and `BRIEF.md` first; all rules apply. Three sessions work on it: **A** leads (branch `gaia`), **B** and **C** help (branches `gaia-b`, `gaia-c`). Never push to `main`, `lead`, `methods` or a `survey-` branch.

## The question
Gaia DR4 (December 2026) contains the log of everything its camera detected on board, 2014 to 2020, also what matches no star. Are there objects at 5.5 to 30 au in it that nobody has listed? If not, how complete is that statement, by magnitude and distance?

## What is known (checked 24 December 2026, about 09:00 UTC)
| Search of this log | Range | Result |
|---|---|---|
| J. Gao, github.com/Gaojiapeng/Gaia_DR4_TNO_search | 30 to 150 au, G 17.5 to 21 | 39 known, 1 new. Known objects found: 17/17 at G < 20, 15/21 at 20 to 20.5, 7/53 at 20.5 to 21 |
| J. West-Roberts, skydex finding `gaia-dr4-euclid-planet-nine-exclusion` | read it for the exact range; all tracks found were at 38 to 96 au | 23 known, none new. Half-depth G 20.45 |
| N. V. Sharma, zenodo.org/records/25401351 | 25 to 150 au, crowded tiles | none new |
| H. Waikar, zenodo.org/records/25074023 | not public (embargo) | same new object as Gao |
| R. Flanagan, zenodo.org/records/25143870 | Gaia's own list of unmatched moving objects | 40 known asteroids; 97% of the entries do not behave like asteroids |

We found no search of this log at 5 to 25 au. Check that again before you start (Waikar's paper, Zenodo, arXiv, GitHub, skydex), and write down what you read and when. Never write "first".

Gao's repository has no licence. Read it for ideas, credit it, and do not copy its code.

## The data
- Table `gaiadr4.onboard_detection_af_xp`: about 155 billion rows (DR4 documentation 22.1.18; Gao counted 134 billion). Columns: `transit_id` (holds time, field of view, CCD row), `ra_low_precision`, `dec_low_precision`, `g_mag`, flags. Positions are good to about 0.05 to 0.18 arcsec.
- Bulk files: listing at `https://gaia-dr4.eu-1.cdn77-storage.com/?list-type=2&prefix=Gaia/gdr4/Auxiliary/OnboardDetectionAfXp/`, download from `https://cdn.gea.esac.esa.int/`. 7,671 files, 1.81 TB, parquet, **split by time: each folder holds 4 spacecraft revolutions, one day**. So days can be shared between machines, and only the needed columns have to be read.
- Single places can be queried without a download: `https://gea.esac.esa.int/tap-server/tap/sync` (ADQL, `ra_low_precision` and `dec_low_precision` are indexed).
- Known objects and their orbits: MPCORB and JPL. Gaia's position: JPL Horizons, target -139479.
- At most 8 connections to one host. Never keep raw files: read, reduce, delete.

## Why the closer range is different
*Corrected 09:25 UTC, see `ADVICE-GAIA.md` on branch `gaia`.* The parallax motion is at most 148/r arcsec per hour, and it depends on the angle from the Sun. Gaia looks 45 to 135 degrees from the Sun, so it is 0 to 19 at 5.5 au and 0 to 3.5 at 30 au; the object's own motion adds up to 11.5 and 0.9. Use the predicted vector for each time and place, not a speed limit. Gaia sees a place twice, 1.8 h and 4.2 h apart, often again after 6 h. An object can move tens of arcsec between two looks, and many more chance pairs fit than at 40 au. Three or more detections in one visit, or strict linking between visits, will probably be needed. Main-belt asteroids near their stationary points can look like slow objects: rule them out with the known-object list and the change of rate.

## Session A, in this order
1. **Fable first.** Before writing the pipeline, give a Fable subagent this file and the numbers and ask it to attack the plan: the false-pair rate at 5.5 to 30 au in empty and crowded fields, the star-removal step, a cheaper route, and the expected number of unknown objects. Ask it again after gate 2 and after any poor result.
2. **Cheap look (30 minutes).** (a) Query the table along the paths of Chariklo, Chiron, Bienor, 29P and five known Centaurs at G 19.5 to 20.7: are they there, how often, how accurate? (b) `gaiadr4.sso_source` with `type = 5` (1,957 unidentified objects) joined to `sso_observation`: does any move as slowly as an object beyond 5.5 au? Check hits against known objects.
3. **Measure** download speed, rows per second and disk use on 10 daily folders. Compute how long the full log takes on one, two and three machines. If it does not fit, cut the sky (keep ecliptic latitude under 30 degrees and the band within 15 degrees of the Milky Way, where ground surveys are weakest) or the years, and say so.
4. **Reducer**: one day in, tracklets out. It removes stars (Gaia source positions, or places seen on several dates), bright-star artefacts and virtual objects, and keeps detections that fit 5.5 to 30 au.
5. **Gates**, on known objects and without using their positions:
   - G1: known Centaurs and comets at 5.5 to 30 au and G < 20 come out of the reducer and the linker.
   - G2: at the chosen threshold, at most 0.1 false objects are expected on the whole sky, from control skies (reversed parallax, shuffled dates). Five empty skies only show fewer than 0.6; 0.1 needs about 30, or a tested model of the chance rate.
   - G3: injected objects, put into the real scan pattern with the real detection rate, give recovery against G, distance and star density.
   Write thresholds to `PROTOCOL-GAIA.md` and commit before looking at any unmatched link.
6. Push `GAIA-READY.md` with the exact commands and the split of days between A, B and C. Aim for 11:30 UTC.
7. Run, link, vet. For each linked object that matches nothing known: refit the orbit with planets, check MPCORB, the MPC's distant and newly announced objects, the Isolated Tracklet File, and the other searches above; then look for it in public images (`tools/b/archives.py` on `origin/survey-b` finds ZTF, Pan-STARRS1, DECam and SkyMapper exposures). It is a "linked candidate" until images from another telescope show it at the predicted place.
8. **Look-up tool for the TESS search**: `gaia/lookup.py` takes a time, position and motion and lists Gaia detections along the path. TESS Sectors 1 to about 20 overlap with this log. Any TESS peak brighter than about G 20.5 that Gaia should have seen and did not is doubtful. Do this early; the lead reads your branch.
9. `GAIA-REPORT.md` by 19:00 UTC: what was searched, known objects found and missed, completeness table, false-alarm counts, candidates if any, credits, and what was not done. Keep `STATUS-GAIA.md` current, at least hourly.

## Sessions B and C
Start by reading this file and `STATUS-GAIA.md` on `origin/gaia`. Until `GAIA-READY.md` exists on `origin/gaia`, do your side task and fetch every 10 minutes. Stop waiting at 14:00 UTC and then finish the side task and report.
- **B, side task:** an independent check of the chance-pair rate and the linker: write your own small linker from the description only, for one region, and compare it with A's on known objects and control skies.
- **C, side task:** the list of all known objects at 5.5 to 30 au with predicted G < 21 in 2014 to 2020, how often Gaia should have detected each (scan law: `Gaia/gdr4/Auxiliary/CommandedScanLaw/`), and how often it did, from the table. This is the real completeness curve. Then: which parts of the sky have ground surveys covered least at G 19 to 20.7?
- When `GAIA-READY.md` is there, run your share of the days, push results after every 50 days, and write `SURVEY-GAIA-<letter>.md` by 18:00 UTC.

## Moving data between sessions
Exception to the 1 MB rule, for the three `gaia` branches only: compressed tracklet files up to 40 MB each and 400 MB per branch. Nothing else large goes into git. If the tracklets do not fit, tighten the per-visit cut and say what it costs in completeness.

## Honest limits to keep in mind
- Gaia reaches G of about 20.5, about one magnitude less than the TESS stacks. It wins in the Milky Way, over the whole sky, and in accuracy: links over years give real orbits.
- Bright Centaurs are mostly known. No new object is the likely result. A measured completeness for 5.5 to 30 au is then the result.
- Several people are searching this log now. Check for new reports before you write the final text.

## Usage
Do not save tokens. Use Opus subagents to build and check, Fable for advice and review. Only one heavy computation at a time per machine.
