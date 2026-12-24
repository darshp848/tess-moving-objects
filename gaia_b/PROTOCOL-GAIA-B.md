# Protocol of the independent linker (session B)

**24 December 2026, 09:38 UTC. Written after region A (sparse), before any look at region G (longitude 80 to 100, latitude -10 to +6) or its controls.**

Input: `virtual_object_flag = 0`. A detection is dropped when another one lies within 0.7 arcsec on a date more than 3 days away (star),
when more than 5 one-date detections lie within 15 arcsec (clump), or when a second one lies within 0.5 arcsec in the same visit (static).
Pairs: gap 1.2 to 4.8 h, motion that a bound orbit at 5.4 to 30.5 au can give, G within 0.6 mag.
Links: seeds from two pairs 4 to 100 days apart, `link.py` with its default settings.

- **Accepted link:** at least 4 visits (3 days or more apart), at least 7 detections, chi2 per degree of freedom below 2 (sigma 0.08 arcsec).
- **Weak link, listed but never called a candidate:** 3 visits, at least 8 detections, chi2 per degree of freedom below 1.
- Outside 5.5 to 30 au (semi-major axis below 5.5 au: mostly Jupiter Trojans): counted apart.
- Controls: 2-day blocks of the sky moved by random 0.15 to 0.5 deg offsets, with the true and with the mirrored Gaia orbit. Same thresholds.

Region A was used to tune the cuts, so its counts are not a blind test. Region G is.

**24 December 2026, 10:12 UTC. Version 2, after a Fable review and tests on region A only. Region G and its controls have not been linked yet; only its star removal, clump cut (13% of the sky lost) and pair count (512,161) were seen.**
- Seeds from two pairs: gap 4 to 250 days (was 100). Reason: Echeclus and 29P were lost to gaps of about 200 days.
- Bound test after the first 4-detection fit loosened to 1.2 times escape speed; radial speed is mostly noise there.
- Growth keeps the branch with the most detections (was: an earlier branch could block a better one by one detection).
- Accepted and weak links must be bound, or close to it (1/a above -0.02 per au). Reason: 43% of chance links are unbound.
- The clump cut uses true angular distances.
- Pair-and-single seeds stay at 36 days. At 100 days there are 350 seeds per pair, which this machine cannot run.
- Region A is run again with version 2, and so are its controls.

**24 December 2026, 11:16 UTC. Crowded comparison asked for by A, before any row of these fields was looked at.**
Input: A's reduced files, folders 580 to 1530 only. Linker: version 2, same acceptance rules. Ecliptic boxes (longitude; latitude):
R1 232 to 252; -10 to +2. R2 262 to 274; -8 to +4 (the densest part). R3 282 to 302; -10 to +4.
If a box gives more than 400,000 pairs, only detections brighter than the G limit that brings it below that number are used, and the limit is reported.
A link that matches no known object is reported to A by number only, with its counts, until A's rules have been applied to it.

**24 December 2026, 12:45 UTC.** R2 and R3 are run with pair-and-pair seeds only: the pair-and-single seeds need more than 30 minutes per field here and the survey share needs the processor. In R1 they added nothing to the accepted links. R2 is cut at G 19.3 (265,026 pairs); at 19.5 it has 1.3 million. R1 and R3 go to G 21. R1 has been named already (23 accepted, 23 known); R2 and R3 have not.

**24 December 2026, 16:10 UTC. Extra boxes with my own linker, before any of them was looked at.**
Why: the two linkers miss different known objects, so a second search adds something where ground surveys saw least (session C: RA 13h to 20h, south).
Input: A's reduced files, folders 580 to 1530. Pair-and-pair seeds, version 2. Ecliptic boxes, in this order (longitude; latitude):
S1 260 to 280; -22 to -10. S2 240 to 260; -22 to -10. S3 280 to 300; -22 to -10. S4 220 to 240; -22 to -10. N1 240 to 260; +2 to +14. N2 260 to 280; +4 to +16. N3 220 to 240; +2 to +14. S5 200 to 220; -22 to -10.
G limit: the faintest of 21, 20.6, 20.3, 20, 19.5, 19 that gives at most 250,000 pairs. Stop starting boxes at 17:20 UTC.
Rule for a link to count: 5 visits, 8 detections, chi2 per degree of freedom below 1.8, bound, 5.5 to 30 au. The 4-visit rule is used only to count known objects.
A link that counts and matches no JPL body or moon is checked by Gaia's tag, then handed to A by transit ids.

**24 December 2026, 16:47 UTC. Second search of the whole band, before looking.** The eight extra boxes gave 162 accepted links, all known, in 10 minutes. So the same search now runs on every box of 20 degrees in ecliptic longitude (from 0) and 12 degrees in latitude (-22 to -10, -10 to +2, +2 to +14, +14 to +26): 72 boxes, folders 580 to 1530.
Same linker, same G-limit rule, same rule for a link to count. Order: by latitude band as listed. No new box after 17:35 UTC; what is not reached is listed.

**24 December 2026, 17:00 UTC.** The same band is run as a control sky (2-day blocks moved by 0.15 to 0.5 deg, Gaia's orbit mirrored, seed 900), same limits and rules.
