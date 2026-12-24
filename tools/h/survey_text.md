# SURVEY-H: fields searched by worker H ({{TIME}} UTC, 24 December 2026)

**In short.** {{NA}} CCD-sectors were searched for slowly moving points of light, at 6 to 18 and at 1 to 6 pixels per day, {{AREA}} square degrees in all, no place twice. {{SECOND}} All known objects between V 20 and V 22 that were on a CCD for more than 20 days were found (28 of 28). Eighteen forward peaks match no known object in `search/known.py`; I judge seven of them to be residue or doubtful from the pictures. **Two of the peaks each fit one orbit with a peak that another worker found in another year. They are possible links, not objects.** Nothing was sent to anyone.

Words: a *CCD-sector* is one of the 16 detectors of TESS during one month. *z* is the signal-to-noise ratio of the summed track after all corrections. *Reversed* means the same search with all motions turned round: what it finds is false by construction and shows how many false peaks to expect. *V* is brightness in magnitudes; a larger number is fainter.

## Results
{{TAB}}

"No match" uses `search/known.py` only. Session K's desk checked these peaks against longer lists; its verdicts are in `KNOWN.csv` on branch `known-desk`.

**Two pairs that fit one orbit** (details, chance counts, boxes and rules: `results/part-a/LINKS-H.md`)
1. S10 1-1 fast (630, 773), z 8.2, with worker B's S37 1-1 fast (1216, 995), z 10.1, two years later. 21.5 au from the Sun, a about 54 au, e 0.63, tilt 24.6 deg, closest approach about 19.8 au. Expected chance links 0.02 to 0.03. No third sector and no ground image looked at. The third sector would be S102 1-3.
2. S27 1-1 slow (120, 2026), z 7.7, with worker M's S13 1-2 slow (73, 1988), z 11.7, one year earlier. 35.9 au from the Sun, tilt 24.4 deg, orbit size poorly known. Expected chance links under 0.05. The two brightnesses differ by 0.6 mag, a factor of 1.7, slightly over the limit of 1.6 in `PROTOCOL.md`. {{S67}}

**Single peaks worth a look** (one sector each, "peak" and no more)
- S27 1-1 slow (1582, 2040), z 11.0, V about 22.4: clean, eight of eight segments positive, but 2 to 10 px from the CCD edge. No link in 299 lists. Session K names one weak entry, GCT0112, whose place along the orbit is not published; 91 of 1,883 shifted tracks get such an entry by chance.
- S17 1-1 fast (1157, 1520), z 9.6, V about 22.3: clean core with a dark spot beside it. No link.
- S31 1-1 fast (1645, 1565), z 8.8, V about 22.6, 18.2 px/day: clean. No link.
- S5 1-3 slow (1781, 1838), z 7.7: clean. No link.

{{S45}}

**A warning for the whole survey.** Some peaks pass all cuts on a few percent of the usual amount of data, in both directions. Over 268 result files, 4 of 6 reversed peaks of z 9 or more are of this kind, and none of 436 peaks of known objects is. `results/part-a/LOW-WEIGHT.md`. This was seen after the fact and is not a tested cut.

## Fields
All fields of part A were claimed by H, J or the lead; H did the ones below, then free fields of parts B and C (S30 1-2, S31 1-1, S27 1-1), all stored under `results/part-a/`. No listed field was free any more at 17:45 UTC.

{{FIELDS}}

## Known objects as a test
{{KO}}

This is a test on real objects, but the brightness is the catalogue value (error 0.3 mag or more) and most are slow: only {{NFASTK}} are in the fast range. No full injection test was run in these fields; the "Depth" columns are the protocol's short test (S/N of V 20.5 sources put into the images, measured along the true track, not found blind).

## Forward peaks, z >= 7.5, no match in `search/known.py`
{{UN}}

## Reversed peaks, z >= 7.5
{{REV}}

## Forward peaks that match a known object
{{KN}}

## How it was done
- Check before the first field: S19 1-2 gave the lead's file again, all counts, depths and peaks of z 7 or more to the printed digits.
- Pipeline commit `0af6b87`, own worktree, nothing changed, no threshold or cut changed. Exception: S67 1-4 needs the newer loader and known-object code (`lead` at `dd42d583`), because `0af6b87` knows sectors up to 55 only. The search code is the same.
- Driver, tables and link scripts: `tools/h/`. The link scripts call session P's code unchanged.

## Problems
- This machine needed 14 to 26 minutes for a field.
- JPL's Horizons service cut connections several times. The driver then started the same command again; finished steps are kept.
- S45 2-4 (second epoch, near the ecliptic): the fast range was stopped by me after 28 minutes, half done, because the machine ran out of memory for it. There is no fast result for that field.

## Not checked
- No ground images for any peak of mine. No independent stack with worker E's code.
- Five of the 14 fast peaks without a match were judged from one picture each, by me alone. Clean pictures prove little near z 7.5: a reversed peak in S31 1-1 looks almost as good.
- The joint orbits of the two pairs were compared with JPL's list only (1,545 objects with a over 15 au and tilt 21 to 29 deg), not with the lists of recent reports. Session K checked the single peaks against those lists by place.
- Objects on a CCD for less than about half of the month, objects that leave it before mid-sector, and backward orbits nearer than about 13 au are not covered by the method.
- Whether the two sides of a pair are equally strong in worker E's or the lead's own second look: not asked.
