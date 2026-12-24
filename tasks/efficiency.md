# Two sessions on doing this better: faster, more accurate, wider (24 December 2026, from about 16:55 UTC)

The owner asked for this in person: "see if there are some methods to increase the efficiency of the work being done. make the search and processing faster, more accurate, and more expansive". Session R (Opus) makes the pipeline faster without losing anything. Session V (Sonnet) finds out where accuracy, sky and speeds are being lost and what would pay most. Read `CLAUDE.md` and `BRIEF.md` on main, `PROTOCOL.md` and `STATUS.md` on `origin/lead`, and `METHODS.md` on `origin/methods` first. All rules hold. Everything ends by 19:45 UTC today.

## Where the time goes (measured from the `seconds` entry of 285 records on all branches)
| Step | Median, fast range | Median, slow range | Sum, hours | Share |
|---|---|---|---|---|
| load | 144 s | 0 (shared) | 8.3 | 26% |
| clean | 174 s | 45 s | 8.8 | 28% |
| search, both ways | 200 s | 23 s | 9.4 | 30% |
| depth (planted objects) | 82 s | 55 s | 5.2 | 17% |

About 12 minutes a field on 4 cores. No single step dominates: even a search that takes no time at all gains a factor of 1.4 only. 118 fields of about 1,600 have been searched. The records do not show the time between fields, for vetting and for follow-up. Nobody has measured that.

## Already tested or in other hands, do not repeat
- Star removal by a joint fit: 0.34 mag worse on real pixels (`assistant/reviews-by-gpt/cloud-star-removal.md`). A matched filter that knows the cleaner is with Astra until 18:45.
- Tracks across chip gaps: branch `chip-gap`. Three sectors added together: `three-sector`. Choice of the next field for linking: `NEXT-FIELDS.md` on `linker`. Tests of detection methods and the floor of the slow search: `methods`.

## Session R (Opus): the same results in less time. Branch `speed`, from `origin/lead`
1. **Baseline first.** Run two fields that are already searched (one sparse, one crowded) unchanged. Record each step, CPU use, waiting on the network and memory. Do the peaks come out as on file?
2. **Write the pass line in `SPEED.md` and push it before any change:** on both fields, forward and backward, every peak of z 6.5 or more comes back within 0.1 in z, 0.5 pixel and 0.1 pixel a day, no additional peak over 7.5, and at least 200 planted objects give the same completeness within the counting error. A faster version that fails goes in the record as failed.
3. **Try in the order of gain per hour of your work.** Ideas, not orders:
   - overlap: fetch and bin the next field while the present one is cleaned and searched (loading waits on the network, the rest on the processor);
   - load: fewer and larger range requests, only the columns needed, binning while reading, single precision or int16 early;
   - clean: spline and principal components shared by both ranges, randomized decomposition, blocks that fit the cache, no work done twice;
   - search: coarse grid first (binned pixels, wide steps in speed), full grid only where something stands out; sums shared between neighbouring tracks in a tree (as in fast dedispersion: Zackay and Ofek 2017; KBMOD: Whidden et al. 2019, Smotherman et al. 2021); reversed search from the same partial sums;
   - depth: planted objects in strips instead of whole chips, one planted cube for both ranges.
   Look for newer work as well (2024 to 2026). Give paper and section for everything you use.
4. **By 17:50 UTC hand the lead what has passed by then,** as a small patch with an off switch, the measured gain in minutes per field, and the test results. The survey sessions change nothing until the lead has written an entry in `PROTOCOL.md`: a survey with two different pipelines must stay comparable.
5. **Then the larger step** for a later campaign: what would the whole archive (about 1,600 fields) cost with your version, on 4 cores, on a 64-core machine, on one graphics card? Measured where possible, otherwise marked as an estimate.

## Session V (Sonnet): where accuracy and coverage are lost. Branch `wider`, from `origin/lead`
1. **Lost time that no record shows.** From the commit times on all branches: time between fields per session, fields or objects done twice, failures and repeats, waiting for others, hours of follow-up per object. What were the three largest losses?
2. **Lost objects.** Of the known distant objects in the searched fields (`results/checks/known_recovery.json` on `lead`, `KNOWN.csv` on `known-desk`): which should have been found and were not, and why: masked star, chip edge, below the floor, wrong speed, crowded field, cut by a filter? Which one change would bring back most of them? How many more false peaks would it cost, from the reversed searches?
3. **What has not been looked at:** sky, sectors, speeds under 1 and over 18 pixels a day, backward orbits, crowded fields, objects that change brightness. For each: expected number of detectable objects from published population models (state the model), cost in machine hours, expected false peaks, and who else is already doing it. Rank by expected real objects per machine hour. An honest "not worth it" is a result.
4. **What do others do better?** Search and read papers and code of 2023 to 2026 on shift-and-stack, on linking, on machine learning for vetting, and on TESS backgrounds. For each method that would help here: what was gained in their test, on which data, whether code is public and under which licence, how long it would take here. Open every paper you cite.
5. **Accuracy of the results.** Formal orbit errors are known to be too small (`assistant/reviews-by-gpt/cloud-orbit-errors.md`). Which steps would make positions, brightness and orbits better for the objects already in hand, at what cost?
6. **Test the best idea,** if it takes less than an hour, on known objects with a pass line written first. Tell session R if it concerns speed.

Write `WIDER.md`: on top a table of at most ten proposals (gain, cost, risk, evidence, who could do it), then the details. First version pushed by 17:40 UTC, final by 19:00 UTC. Mark each number as measured, from a paper (which), or guessed.

## Both
- Push after every step. One heavy computation at a time on a machine. At most 4 parallel requests to one host.
- Do not touch other branches. Put advice for the lead into the first lines of your own report; the owner's assistant passes it on.
- Say plainly what you did not check.
