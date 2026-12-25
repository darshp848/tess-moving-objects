# P4, round 3 again on shifted copies: plan

Written 25 December 2026, 04:51 UTC, before any copy was read. The real result was known. AI session; nothing was sent to anyone.

**Question:** how often would the search of round 3, moved to another part of the same images, find linked spots by accident?

1. **Images:** the three that counted in step a: 21 July 2017 r, 25 July 2017 r, 21 August 2017 r. The 29 October 2015 z image belongs to step b and is read only for copies that link two or more nights, as it was for the real object.
2. **Offsets:** one common shift for all nights. Lattice along the long axis of the regions (84 arcsec) and across it (12.6 arcsec), so no two regions share sky on any night. All shifts are over 90 arcsec, so none touches the real region.
3. **Sky used:** the chip of the real place in each exposure, and one other chip of each exposure for a second base shift that suits all three. By the outlines of the chips the first set gives about 130 offsets, so two sets should pass 200. The number that can be used is reported.
4. **Same steps as round 3:** same star shape, same images of other dates (up to five), same limits: S/N 5, G 21.6 to 23.6, `ref_sn` 5, still sky under 3.5, region 1.3 times the formal one plus 0.5 arcsec. A copy is used if at least half of its region is usable on all three nights.
5. **One orbit:** the spots of a copy are moved back by its shift and fitted with the TESS track and the 12 places of 2023 to 2025, chi-square chance 0.01 or more. This is the same as moving those places by the shift.
   All spots in a region are tried, not only the best one, so accidents have more chances than the rule gives.
6. **Count:** copies with one or more spots, with two or more linked nights, with three linked nights. For any copy with two or more, step b follows: new orbit, 2015 region moved by the same shift.
7. **The real place goes through the same code** as a check.
8. **Chance** = (1 + copies that do as well) / (1 + copies). The limit is 1 in 100.
