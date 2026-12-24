## Disagreements and sentences that say too much

1. **A7 (peak 2).** `METHODS.md` says "confirmed from the ground". Its evidence is sums of many nights. No night of ours shows it alone. `STATUS.md` says "linked candidate" and does not mention that two other telescopes measured it in December 2025 and January 2026.
2. **A3 (peak 4).** `STATUS.md` says "confirmed", session R says "linked candidate with very strong stacked support". Since then session A found single nights with a rule pushed first. Three of them pass in few or no empty places (2010-11-07, 2011-10-23, 2013-01-01). That meets the wording, but session R's own code got 4.7 on 2011-10-23.
3. **A9 (Sector 11).** The orbit file has e 0.998, the notes 1.004 +- 0.004, the second reader +- 0.010. Do not write "hyperbolic". The February 2019 positions were not accepted by result 5 and are still in the orbit. The rule for the May 2018 night cannot be shown to be older than its result.
4. **A9.** Worker E's box for Sector 37 has the time 14:12 and says "before any of those CCDs was loaded". The lead had the result at 13:49 and worker N at 13:59. The box of 13:02 (linker) is the one that counts.
5. **S27 1-4 peaks.** `STATUS-M.md` and `SURVEY-M.md` have the two identities swapped. (819.6, 1979.6) is TNO-9 = S13 (995, 1995). (740.1, 1969.5) is probably Candidate-1 = S13 (869, 1928). Sessions G and P have it right, from orbits.
6. **A5 (S7 1-4).** Session F and worker E write "Sector 34 not looked at" and "one sector only". Worker N has a blind peak of z 8.2 within half a pixel of the place that E's orbit gave. This is a strong point nobody has written down.
7. **A8 (Sector 2).** `STATUS.md` still says that Sector 44 will decide. It passed at 13:19. The same table does not list the failures in CFHT 2019 and ZTF 2018 to 2019.
8. **A2 (Sector 17).** `STATUS.md` still says "linked candidate". It is confirmed on single nights and reviewed. It is not a Centaur (a 33.3 au).
9. **A2, brightness.** Session A, session R and ZTF differ by up to 0.5 mag.
10. **A3, brightness.** Three values of r: 22.25, 22.33, 22.61.
11. **C4 (peak 1).** `STATUS.md` says that ZTF "counts mildly against it". Worker B and the methods session say that ZTF does not decide.
12. **B13 (2026 ES136).** Session F: "already known". Session R: "probably". The second is safer.
13. **A4, A6.** `STATUS-D.md` says "review under way". No review is on file for either.
14. **A4.** "Confirmed" holds, but the magnitude jump of January 2019 is open, and one rule was loosened after a look.
15. **The words "independent review".** All reviewers are AI sessions. No astronomer has looked at any object.
16. **A5.** Session F's record says "six more" DECam nights in one place and "five more" in its summary. Its table has five.
17. **`results/CANDIDATES.csv`** lists peaks without their later fate. It still shows rejected and known ones side by side.

## Missing checks that matter most

1. **A11 (S18 1-3): compare the fitted orbit with GCT0287, GCT0301 and all lists.** No orbit is on file.
2. **A13 (S20 1-1): compare with the measured positions of HSC0857**, then the MPC orbit file, the tracklets and a chance rate.
3. **Session K stopped at 13:55 UTC.** Not run, among others: S12 1-4, S19 1-3, S27, S28, S32, S34, S36, S37, S38, S47. Many peaks in C depend on it.
4. **Han et al. 2026.** I compared i and r of A1 to A7 and A13 with the 19 rows of the table in `LITERATURE.md`. No row is within 1 deg and 3 au. This is a look at rounded numbers in two frames, not a fit. A8, A9, A10 and A12 also have no like row. A11 has no orbit to compare.
5. **A8: put the state vector of the three-sector orbit in the repository** and run the known-object lists with it. So far only the Sector 2 place was compared.
6. **A9: the DECam part of the review and the clean test of 13 July 2018 (rule 12).** Both open. Then the MPC tracklet file on the joint orbit.
7. **A5: joint fit of Sectors 7 and 34.** Cheap.
8. **A4, A5, A6: a review by a session that has not seen the work.** For A4 the 0.9 mag jump first.
9. **A6, A7, A12: read the newest MPC files again on the day of any report.** Others have measured these and may be following them. Asking anyone is the owner's decision.

