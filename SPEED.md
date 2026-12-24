# SPEED: the same search in less time (session R, branch `speed`)

## For the lead (updated 18:18 UTC, 24 December 2026)
**One field takes 7 to 8 minutes instead of about 17 (one measured before, two after), on the same 4 cores, with the same peak lists.** Nothing changes unless you switch it on. Survey sessions: adopt nothing until the lead has written an entry in `PROTOCOL.md`.

- **Patch:** `speed/fast.patch`, only files in `search/`, against `origin/lead`. To take it: `git fetch origin speed && git checkout origin/speed -- search` (your `search/` has not changed since my branch point; if it has, use `git apply speed/fast.patch`).
- **Switch:** `TESS_FAST=1` in front of the usual command. Without it the old code runs. `TESS_FAST=load,clean,search,depth,report` picks parts.
- **What was compared:** the peaks with z 6.5 and more in the record files, forward and reversed, fast and slow, also those that fail the cuts: 147 in S22 1-4 and 187 in S19 1-2. All are there, none is added, and z, place and speed agree to better than 0.0001. The depth figures are equal too.
- **Planted objects (point 3), S22 1-4, 17:51 UTC:** 400 fast and 400 slow objects of V 20.5 to 22.7. Old and new code find the same ones: 281 fast, 203 slow. **S22 1-4 passes all points.** S19 1-2, 18:17 UTC: the same 273 fast and 195 slow objects by both. **Both fields pass all points.** An unchanged run of S19 1-2 on this machine took 817 s, the new one 419 s.
- **Connections:** my task allows 4 to one host, so the new loader uses 4. `TESS_CONN=8` gives the old number, which `CLAUDE.md` allows. I have not tested it.

## Minutes per field, before and after (measured, one job at a time)

| Step | S22 1-4 old | S22 1-4 new | S19 1-2 new | What was changed |
|---|---|---|---|---|
| load | 118 s, 8 connections | 201 s, 4 connections | 145 s, 4 connections | one process with threads, decoding and medians in C. CPU use falls from 74% to 19-37%. The rest is waiting for the network |
| list of known objects | 196 s, of which 146 s once per 13 sectors | made while loading (29 s in the first run) | on file | runs beside the load |
| clean, fast | 217 s | 78 s | 85 s | blocks that fit the cache, medians by a sorting network, C for the filter |
| search, fast, both ways | 217 s | 91 s | 101 s | track list, noise, refinement in C; grid sums only where they can reach the floor |
| depth, fast | 119 s | 42 s, then 18 s on S19 | 18 s | planted objects only in the two strips, no copy of the 5 GB cube |
| peak report and pictures, fast | 151 s, not in the old records | 10 s | 21 s | places of known objects computed once, not again for every peak |
| clean + search + rest, slow | 161 s | 60 s | 47 s | the same |
| **sum** | **1,180 s (1,034 s without the 146 s)** | **about 484 s** | **419 s** | |

## Pass line (written 16:51 UTC, before any change to the code and before any baseline result was read)

Test fields: **S22 1-4** (sparse, 1,248 frames) and **S19 1-2** (crowded, 1,155 frames). Both have been searched before. The reference is the unchanged code of `origin/lead` run on this machine from download to peak list. It is first compared with the lists on file.

A version passes only if all of this holds, on both fields, fast and slow range, forward and reversed:
1. **Peaks.** Every peak of the reference list (final list: after cuts, local S/N and removal of duplicates) with z of 6.5 or more is in the new list within 0.1 in z, 0.5 pixel and 0.1 pixel a day. The new z may be under 6.5 by that 0.1. The place is the one at mid-sector.
2. **No additional peak over 7.5** in the new list.
3. **Planted objects.** At least 200 for each range, put into the images before star subtraction, same objects for both versions, blind search, same rule for "found" as in `PROTOCOL.md` (3 px, 0.35 px/day, z 7.5, cuts). The number found may differ by at most the counting error of the pairs: |only old - only new| <= sqrt(only old + only new), and never by more than 2% of all planted.
4. **Depth figure** (`depth.py`, S/N of V 20.5): median within 2% of the reference where that step is changed.

Also reported, without a limit: all raw hits per tile before the cuts, and new peaks between 6.5 and 7.5.
A version that fails stays in this file as failed. If a limit turns out to be tighter than the difference between two runs of the unchanged code, I say so and do not move the limit.

Times are wall-clock from the machine, one heavy job at a time. CPU use, network and memory are sampled every second (`speed/monitor.py`).
