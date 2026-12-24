# Session T: rules, written before the later sectors are opened

## Entry 1, 24 December 2026 (time of the commit), before any image of Sector 59 or 73 has been cleaned here
Pilot: S19 1-4 with S59 1-4 and S73 1-3, slow range (1 to 6 px/day), code of `lead` with 3 h bins.

**Method.** First-sector peaks with z >= 6.0 that pass the standard cuts (grid floor lowered from 6.0 to 5.4, so that peaks refined to 6.0 are complete). For each: bound orbits (e < 1, 17 to 192 au), on a grid in distance and radial speed, sky motion free within 0.15 px/day of the peak. In the later sectors every track with S/N 2.5 or more is kept in a loose list. All pairs (one entry from each list) that lie on one allowed orbit are tried, the best are refined with direct sums in all three sectors.
Joint S/N = sum(a_i z_i) / sqrt(sum a_i^2), a_i = S/N of a source of fixed brightness in that sector. Equal brightness: chi-square of the three S/N about one brightness (20% model error allowed), 2 degrees of freedom, at most 20.

**Pass line.** Fixed in Entry 2, from shifted sets only: the places predicted in both later sectors are moved, each by its own random offset, at least 500 sets of the whole peak list. Each later sector must have S/N 3 or more. The joint S/N line is the lowest value (steps of 0.1) at which the shifted sets give fewer than 0.1 false ones for the whole pilot, upper 95% limit. The sets count the many paths tried, because each set does the same search. The unshifted places are not opened until Entry 2 is pushed.

**What is compared.** 400 objects, V 21.5 to 23.0 in S19, random bound orbits, on all three chips at mid-sector, planted in the 1 h bins before star cleaning.
- *Present rule (used for the 0.15 mag decision):* S19 z >= 6.5 after cuts, and S59 or S73 z >= 6.5 after cuts. This is the linking list, the least strict rule in use.
- Also reported: S19 z >= 7.5 then 6.5 in a later sector (the follow-up rule); any two of the three sectors at 6.5.
- *Three sectors together:* S19 peak z >= 6.0 after cuts, then the pass line. Found means: final orbit within 3 px and 0.35 px/day of the planted one in all three sectors.
- Gain = difference of the magnitudes at 50% found, from a fit of a logistic curve with a free upper level to each; error from 1,000 resamplings of the objects. Under 0.15 mag: the pilot stops there, the real peaks are not opened as a search, and only the known answers are run.

**Known answers.** Peak 4 (S19 (71.9, 1900.3)) and 2010 WD81, the known distant objects seen in all three chips. Both must come back.

## Entry 1b, before any image of Sector 59 or 73 has been cleaned here
In the first sector alone, planted objects of V 21.5 to 21.75 are found at z >= 6 in only 36% of cases, and none beyond V 22.25. The 50% points of all rules lie at the bright edge of the planned range or beyond it. So 400 more objects of V 20.25 to 21.5 are planted in the same images, 800 in all, with fresh orbits. Nothing else changes.
The first sector counts in the joint S/N with at most 7 (its real value stays in the test of equal brightness). Without this a strong first-sector peak would pass the joint line with noise in the later sectors.
Shifts: sideways to anywhere on the chip but at least 128 px, up to 160 px along the track, separately in each later sector.

## Entry 3, variant "start from any sector", written before its shifted sets are run
(Entry 2, the pass line of the pilot itself, follows when its 500 shifted sets are finished.)
Why: on planted objects the gain of the pilot is small, because every object still needs a peak of 6.0 in one fixed sector. On planted objects only, starting in turn from the peaks of S19, S59 and S73 finds more (first look at a trial line of 9.7: +0.17 mag against the present rule, +0.13 against "any two of three at 6.5"). These numbers were seen before this entry was written.
- Start lists: peaks with z >= 6.0 that pass the cuts, forward only, from each of the three sectors. For S59 and S73 the survey's grid floor of 6.0 is kept, as for the planted objects.
- Same joint search, same cuts. Segment test: chi-square of the 8 segments in each of the two other sectors at most (3.5 dof + 4) x (1 + 0.09 z^2 / 8), which allows 30% model error as in the survey's slow range.
- Line: lowest joint S/N (steps of 0.1) at which all three starts together give an upper 95% limit under 0.1 false ones per pilot. At least 250 shifted sets per start, 500 if time allows.
- **The real peaks are opened with this variant only if its gain at that line, against the present rule, is 0.15 mag or more.** The gain against "any two of three" is reported next to it.
- Whatever passes gets the known-object check and is at most a "linked candidate".
Note: the planted images also hold the real peaks of S19. Their joint results were written to a file by the planted run. The evaluation leaves them out and nobody has looked at them, except that the known object 2010 WD81 was printed once (joint 18.1).

## Entry 2, the pass line of the pilot, from 500 shifted sets of the 34 first-sector peaks, before any real peak is opened at its true place
- **Joint S/N 9.8 or more** (first sector counted with at most 7), each later sector 3.0 or more, equal-brightness chi-square at most 20.
- Orbit: energy at most 1.1 of the escape energy and forward speed above -0.05 of the escape speed (room for the error of the motion).
- Segment test in both later sectors as in Entry 3.
- Counts: 31 false passes in 500 sets, 0.062 per pilot, upper 95% limit 0.084. At 9.7: 0.080, limit 0.104. The chip is not equally noisy: weighted to the rows of Sector 73 where the real strips lie, 0.074 at 9.8.
- Each peak refines at most 30 orbits, in the shifted sets, the planted objects and the real run alike. (An independent review found 120 for planted and real peaks; changed, and the planted run repeated.)
- The segment test and the room in the orbit limits were chosen after looking at shifted sets and planted objects, not at real peaks.
- What is opened next: only the two known answers, peak 4 and 2010 WD81, unless the gain at 9.8 is 0.15 mag or more.
