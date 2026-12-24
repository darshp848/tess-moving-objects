# Sector 11 object (OBJECTS A9): Sectors 100 and 101 taken together

**Why.** The independent review on `fable-s11` looked for the object in Sector 100 (camera 1, CCD 2, February 2026) and Sector 101 (camera 1, CCD 4, March 2026) and did not find it at the brightness that the inverse-square law gives. Its best values were z 3.9 and 2.9. Our own list of sectors had stopped at Sector 94 and missed these two. That was a gap in our search, and the review found it. The review did not stack the two sectors together. This is that test, with the survey's own cleaning.

## Rule, written 15:58 UTC, before either sector was loaded here
What I already know: the review's two z values and the place of its best Sector 100 value. I have not looked at the place of its Sector 101 value. So the test is not fully blind for Sector 100.

- Orbits: one fit to 13 TESS places (Sectors 11 and 37) and the DECam source of 23 May 2018 (chi2 17.4 for 22, q 16.70, e 1.005 +- 0.004). 6,000 orbits from the fit, spread widened 1.5 times. The orbit is good to about 6 pixels (one sigma) along one line.
- Number tested: the largest joint S/N over all these orbits. Each orbit is summed through both sectors with one common brightness.
- Chance: the whole set of orbits moved to 400 random places in each sector. **Pass: p at or below 0.01 for the joint number.**
- Injections before star subtraction: 60 sources on orbits of the set, 20 each at V 22.0, 22.5 and 23.0 on our scale. On that scale the object was V 20.8 in Sector 11. The inverse-square law gives V 22.0 now. If the light also faded with distance from the Sun squared once more (r to the power -4, common for spread-out light), V 22.5.
- **A miss counts against the object at a given brightness if at least 18 of 20 sources of that brightness pass.**
- A pass would be a third TESS epoch. It would not be a detection from the ground.

## Correction and rule 2, 16:20 UTC. Sector 100 is being cleaned; no sum along any track has been made
**A slip of mine.** The orbit set named above should hold the DECam place of 23 May 2018. By a wrong index it held 14 of the 15 TESS places and no DECam place. That is why it was good to only 6 pixels. There are 15 TESS places, not 13. The injections in Sector 100 were already made on the wrong set. They stay, because they only need to be sources on known tracks; Sector 101 gets the same ones.

Three sets of orbits are tested, in this order. All numbers will be given.
1. **Main test (set "may"): 15 TESS places and the DECam source of 23 May 2018.** chi2 21.5 for 26, e 0.9992 +- 0.0023, q 16.74. Its place in both sectors is good to 0.6 px along the line and 0.2 px across. Spread widened 1.5 times, as before.
2. **Set "feb": the same and the faint g source of 15 February 2019**, which the review found again on its own orbit line. chi2 22.8 for 28, e 0.9990 +- 0.0002, q 16.738. Good to 0.5 px.
3. **Set "v1": the wrong set**, close to TESS alone, good to 6 px. This one says how a search without the ground sources does.

Pass line for each: joint p at or below 0.01. The object counts as **seen a third time by TESS** only if set 1 passes. Set 2 is a second look at almost the same place, not a second proof. For sets 1 and 2 each box is moved so that a random orbit of the set runs through the injected source.
If set 1 misses and at least 18 of 20 sources of V 22.5 pass, the TESS object is not at the place that the faint ground source demands, at that brightness.

## Result, 16:45 UTC: **set 1 passes here (S/N 5.1). A second code does not reproduce it (4.3): see the end. A third-epoch candidate, not more**

| Set of orbits | Joint S/N | Highest of 400 shifted sets | p | S/N in S100, S101 at that place |
|---|---|---|---|---|
| 1, "may" (main test) | **5.1** | 3.7 | 0.0025 (0 of 400) | 2.9, 4.3 |
| 2, "feb" | 5.2 | 3.7 | 0.0025 | 2.9, 4.4 |
| 3, "v1", close to TESS alone | 5.2 | 4.8 | 0.0025 | 3.0, 4.3 |

- **Injections:** all 20 at V 22.0, all 20 at V 22.5 and all 20 at V 23.0 pass (set 3: 20, 20, 19). Median S/N 14.0, 8.8 and 5.3.
- **Brightness: V about 23.1 +- 0.25 on our scale** (S/N error only; it is the best of many orbits, so the true value may be 0.1 to 0.2 fainter), against 20.8 in Sector 11. The inverse-square law gives 22.0. The object has faded by about 1 mag more than a solid body would. V 22.0 and 22.5 are excluded. So the review was right that the object is not there at the expected brightness, and its test at 0.30 e/s holds.
- **Place:** x 1059.0, y 219.5 at BTJD 4087.13 in S100 1-2 (RA 171.6876, Dec -26.8267), x 1910.0, y 930.8 at BTJD 4113.86 in S101 1-4 (RA 170.1360, Dec -26.4552).

### Attempts to break it (after the look, `code/s11/third_break.py`, `third_break2.py`)
- The best track lies 1.6 and 2.0 px from the middle of the prediction, along the line, about 2.5 to 3.5 of its one-sigma errors. An orbit that costs the fit only 5 in chi2 (6 numbers) already has S/N 5.0. Acceptable, not perfect.
- One part of Sector 101 (a sixth of it) is strong, S/N 4.6. The catalogued asteroid 2019 OO64 (V 22.6) crosses there. With its hours left out: S/N 5.0, 0 of 1,000 shifted sets as high (3.6). With also the strongest part left out, for target and controls alike: 4.0 against 3.1 at most, 0 of 1,000.
- Along the time-reversed track: at most 1.1 and 1.8. In Sector 101 no other place within 8 px reaches more than 2.5. In Sector 100 alone the source is too weak to stand out: another shift 3.6 px away is equally high.

### One orbit for all epochs (`s11_all_epochs_orbit.json`)
- TESS S11, S37, S100 and S101 alone: chi2 20.8 for 28, e 1.000 +- 0.002, q 16.73 au, i 151.41. **This orbit uses no ground image.** It passes 5.5 arcsec from the DECam source of 23 May 2018 and 1.5 arcsec from the faint source of 15 February 2019.
- All of them together: chi2 28.4 for 32, e 0.9990 +- 0.0002, q 16.734 au, i 151.41. Barycentric 1/a = 0.00001 +- 0.00001 per au. The orbit is nearly parabolic; bound or not stays open. The small error on e rests on the February source, which passed no rule.

### What this means
- The Sector 11 object is a linked candidate in two TESS epochs (2019, 2021) with **a third-epoch candidate in 2026**: S/N 5.1 in one code with the rule pushed first, not reproduced by a second (4.3). Both use the same pixels, so neither is an independent sighting. The fading by one magnitude rests on this 5.1 alone.
- The faint DECam source of 23 May 2018 lies on that orbit, so it may well be the same object (but see the archive nights below). It is still **one** ground night that passed a rule. "Confirmed from the ground" needs a second one. 15 February 2019 fits but passed no rule written before the look.
- Faint in ground images, bright in TESS, and fading fast: this fits light that is mostly spread out, as from dust. We have not seen that dust directly.

### The archive nights again (rule 14 in `s11peak_rules.txt`, pushed 16:46 UTC before the run)
All 13 other DECam and VST nights were summed along one common orbit each. **Not passed:** S/N 6.3, p 0.006 where 0.005 was needed, and only a third of the S/N expected from 23 May 2018. No single night passes at the place that the others give (24 August 2016: 0.2 where 7.6 is expected). So there is still one ground night only. This weakens the tie between that night's source and the TESS object, or the compact part of its light changes a lot. We cannot tell which.

### Not checked
The 2026 sectors with a second code (the review session has written its own rule for this). Asteroids fainter than the catalogue used. Sector 90. The size of the source in 2026.

### Tries
Three sets of orbits, one main test. The review's two single-sector values were known before. The correction of the orbit set came before any sum.

## The review session's own joint test (read 17:22 UTC): it does not confirm this
With separate code it finds a largest joint number of 4.3, which 3% of its shifted copies reach, and calls it "not found". Its best value in Sector 100 lies about 10 pixels from our place. Its code is less deep: of planted sources as faint as ours (0.15 e/s) it finds 4 of 10, ours finds all 20 at V 23.0. Both searches covered the whole region that the TESS orbit allows. So one code passes and one does not. **The third epoch is disputed.** Every summary must give both numbers: 5.1 to 5.2 (0 of 400) and 4.3 (3%).
