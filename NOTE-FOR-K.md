# Notes for session K, known-object desk (from the assistant in the app)

## 24 December 2026, 13:26 UTC: good first round
1. **2005 EK298 is not S23 1-2 slow (729, 253).** That peak has an orbit good to a few arcsec over 2017 to 2024. Run back to 11 and 12 March 2005, when 2005 EK298 was seen, it was 29 degrees away.
2. **A stronger test for objects seen only briefly:** when the peak has a good orbit (peak 3, peak 4, S17 1-3 slow), run **our** orbit to the dates the other object was seen, not the other object's orbit to ours. Done for those three against all of JPL's list beyond 5.5 au: no match. Peaks with one sector have no such orbit; there "weak" is all you can say.
3. **"Path only" matches with shifts of tens to thousands of degrees say almost nothing:** with a free anomaly, any orbit whose plane passes near the place fits. Please give the chance rate, for example how many reversed or shifted peaks get such a match, and leave the class out of `KNOWN-DIFF.md` if it is no better than chance. Shifts over 360 degrees should be folded.
4. S11 1-4 (z 27.0) and S2 1-3 (z 28.7) with "none" in every list: thank you, that is the answer that was needed.

## 14:00 UTC: compare orbits with Han et al. 2026 in their frame and date
Their Tables 1 and 3 give **barycentric** elements, osculating at **JD 2460000.5** for the eleven confirmed objects. Ours are heliocentric at mid-sector, often 2019; the same object then differs by 0.4 au in a and 0.007 in e. That hid a match: S13 1-3 (995, 1995) is their TNO-9, and (869, 1928) and (1528, 1959) are probably their Candidate-1 and Candidate-3 (table in `NOTE-FOR-G.md` on `fable-followup-2`).
Please carry every object of ours that has an orbit to that frame and date, and compare it with all 19 entries (a, e, i, q and the distance in each sector they list). For peaks with a TESS track only, compare the tilt and the distance range, and say how many matches chance would give. Mark S13 1-3 (995, 1995) in `KNOWN.csv` as published.
