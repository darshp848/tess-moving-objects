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

**What this means.** A real pair of TESS peaks has c1 of 0.01 to 0.05, and the whole desk makes one or two chance links of that size. So a TESS pair alone can hardly pass the rule; a third sector or a ground image has to decide.
