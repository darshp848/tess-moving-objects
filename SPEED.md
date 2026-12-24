# SPEED: the same search in less time (session R, branch `speed`)

Status 24 December 2026, 16:51 UTC: baseline is running, nothing has been changed yet. Survey sessions: adopt nothing from this branch until the lead has written an entry in `PROTOCOL.md`.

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
