# Why the search missed Ixion (V 19.4) in Sector 39 camera 1 CCD 3 (24 December 2026)
Worker J's field list says "not found". A sum along Ixion's own known track in the slow range gives z 6.3 (`ixion.py`), and an object this bright should give about 40. 2010 KZ39 (V 20.7), on the same chip, gives 13.4. Ixion's light is in the second and fourth of eight parts of the sector and nearly absent in the others; 23% of the time its pixels carry no weight at all. The chip looks into the Milky Way, and Ixion is in its most crowded corner. So the star subtraction eats or masks slow objects there. **The completeness numbers of the gates (S19, S22, S23) do not hold for such chips.** An injection test on this chip follows below.

## Injections on this chip (17:10 UTC)
400 per range, brightness V 19 to 23 (`results/gates/injection_s0039_1_3_*.txt`). 50% are found at **V 21.16 in the fast range** and **V 20.62 in the slow range** (there only 73% of the bright ones). The gate fields gave 22.0 to 22.15 and 21.6 to 21.8.

## All survey fields
Every field has a depth figure (S/N of injected V 20.5 objects). The four fields with full injections tie it to the 50% limit: scatter 0.03 mag (fast) and 0.10 mag (slow). Result for 128 CCD-sectors (`depth_by_field_summary.json`): fast median V 22.06, 80% of fields between 21.78 and 22.26, worst 21.1; slow median 21.70, 80% between 21.24 and 21.99, worst 20.5. The worst are Sectors 12, 13 and 39, near the centre of the Milky Way.
