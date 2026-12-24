# STATUS, linking desk (session P, 24 December 2026)

- Branch `linker`. Rules `PROTOCOL-P.md` (12:46 UTC, before the first link). Results `LINKS.md`, `NEXT-FIELDS.md`, `BOXES.csv` (append only), `results/part-linker/links.json`.
- One round = `tools/p/round.sh`: all peak lists of all branches (z >= 6.5, both directions), all pairs of sectors, chance rates, next fields. Only new pairs of lists are computed.
- Survey fields run here use `search/` of `lead` at `e71511d`. Against `0af6b87` of READY.md only the loader (several processes, bit-identical bins, `c9206c4`) and the known-object list (later sectors) differ; cleaning, search and cuts are the same files.

## Tests, 12:45 to 13:03 UTC
| Test | Result |
|---|---|
| Geometry rebuilt from the pushed JSON, against the track ends saved by the search | at most 0.07 px in 70 lists (the saved ends are rounded to 0.1 px) |
| Fast linker against worker C's `link.fit`, 160 right and 480 wrong simulated pairs, 27 d to 6 years apart | same verdict in all 640; 157 of 160 right pairs link, 3 of 480 wrong ones |
| Known objects found in two or three sectors | all 13 pairs of 11 objects link (Makemake, 2003 VS2, 2010 WD81 three times, 2007 XV50, 2019 BX15, 2005 QU182, 2014 QX441, 2010 RO64, 2010 RN64, 2003 UT292, 2002 VE95). No link between two different known objects |
| Peaks 3 and 4 of the lead (confirmed from the ground) | both link again: chi-square 0.1 and 0.9 for 3, c1 about 0.035 and 0.05 (lead: 0.028 and 0.030) |
| S3 1-3 with S30 1-3 | the best link of the first run, c1 0.017. Worker C then showed that it is 2026 XB1 = GCT0204, reported by others |
| Expected chance before a field is searched, against c1 after it | rough: two pairs within a factor 2 to 3, two 7 and 17 times too low |
| Check field S19 1-2 on this machine (13:03 to 13:18) | same counts, same depth, all 88 fast and 32 slow peaks the same as the lead's |

**What this means.** A real pair of TESS peaks has c1 of 0.01 to 0.05, and the whole desk makes one or two chance links of that size. So a TESS pair alone can hardly pass the rule; a third sector or a ground image has to decide.

## For the lead, 14:17 UTC: the bright peak of S11 1-4 is in Sector 37 too, on one orbit; boxes for a third sector
Worker N searched S37 1-2 after its box was written here (13:02 UTC). The S37 1-2 fast peak (375, 1525), z 23.4, and S11 1-4 fast (973.4, 1831.6), z 27.0, fit one orbit: chi-square 5.8 for 3 (probability 0.12), T 6.5 with brightness (0.13 mag apart) and in-sector distances (15.7 and 17.8 au fitted, 16.5 and 17.6 on the orbit). 71 pairs were tried, one links.
**Orbit from the two lines: r 17.5 au in 2019, i 151 deg (backward), perihelion about 16.7 au, eccentricity close to 1.** The size of the orbit is not measured: the fit stops at the edge of bound orbits. Known-object status: session K and the lead. The ghost test of `ADVICE.md` 14:00 still has to be done; a ghost would hardly follow one Sun-bound orbit over two years on two CCDs.

**Rule for a third sector, written before any image of these CCDs was loaded** (`tools/p/third.py`, cloud of the joint fit):

| CCD | x, 95% | y, 95% | speed px/day | Expected z |
|---|---|---|---|---|
| **S100 1-2** | 1036 to 1077 | 204 to 240 | 9.4 | about 20, if the brightness and depth are alike |
| S101 1-4 | 1886 to 1938 | 915 to 944 | 10.8 | about 20 |

Pass: a forward peak with z >= 7.5 inside the box widened by 30 px (15 px as usual, doubled because an orbit just over the bound limit is not in the cloud), speed within 0.5 px/day, and one orbit for all three sectors (fit probability over 0.001). This desk runs S100 1-2 itself after S47 1-1; S101 1-4 is free.

## For the lead and session G, 13:34 UTC: both S13 1-3 slow peaks come back in Sector 27
Worker M searched S27 1-4 after its boxes were written here (13:02 UTC; claimed by M at 13:13). `tools/p/pair.py`, all 18 pairs of S13 1-3 slow (z >= 7.5) with S27 1-4 slow (z >= 6.5) tried, two link:

| | S13 1-3 slow | S27 1-4 slow | Orbit from the two TESS lines only | chi2 for 3 | Orbit of session G from the ground |
|---|---|---|---|---|---|
| p1 | (868.5, 1928.2), z 8.7 | (740.1, 1969.5), z 10.6 | r 33.75 +- 0.21 au, i 18.6, a 60, e 0.49 | 1.2 | r 33.90, i 18.5, a 52.7, e 0.36 |
| p2 | (994.7, 1995.3), z 8.7 | (819.6, 1979.6), z 12.5 | r 30.40 +- 0.17 au, i 16.7, a 39.9, e 0.27 | 4.7 | r 30.48, i 16.7, a 39.6, e 0.25 |

G's orbits do not use Sector 27. Carried there, they pass 1 arcsec (p1) and 6 arcsec (p2) from the two peaks, and the speeds agree within 0.5 arcsec/day (`tools/p/orbit_at_peak.py`; one pixel is 21 arcsec). So the ground orbits, two TESS sectors 13 months apart and two separate codes agree for both objects.
The known-object checks are session G's and K's; for p2 they are still open. The chance rate of the two links follows with the next round. The third peak there, (1527.8, 1959.3), has no partner at z >= 6.5 in S27 1-4.
