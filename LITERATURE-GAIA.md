# Searches of Gaia DR4's on-board detection log for solar system objects

All read on 24 December 2026, 09:05 to 09:16 UTC. Apart from DPAC's, we saw no sign of peer review.

| Author, link | Read | Distance | G | Result | Linking rule |
|---|---|---|---|---|---|
| DPAC (the Gaia team), [DR4 documentation 12.2.5](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu4sso/sec_cu4sso_dataproperties/ssec_cu4sso_unmatched_search.html) | full section | none set; along-scan motion above 1.5 mas/s (5.4"/h) | not stated | about 2,540 unmatched bundles, data after 1 Dec 2016 only | 2 consecutive looks with matching motion and G, or a chain of 3 or more |
| J. Gao, [GitHub](https://github.com/Gaojiapeng/Gaia_DR4_TNO_search) | README, results, code headers | 30-150 au | 17.5-21 | 39 known, 1 new | 2 or more detections per visit, 4 or more visits within a year, then an orbit |
| J. West-Roberts, [skydex](https://skydex.org/gaia-dr4-euclid-planet-nine-exclusion) | full text | 38-1,550 au; 150-1,550 in 140 crowded tiles | recovered 17.2-20.6 | 23 known, 0 new | paired visits, parallax grid in 1/r, Kepler orbit |
| N. V. Sharma, [Zenodo 25401351](https://zenodo.org/records/25401351) | LaTeX source, nearly all | 25-150 au, 1,062 crowded tiles | 16.5-20.68; 20.25 in the densest | 2 recovered, 0 new | 3 or more in a line in one visit, 0.25-7.5"/h. Uses `all_source_astrometry`, not the log |
| H. Waikar, [Zenodo 25074023](https://zenodo.org/records/25074023) | description only; files embargoed to 1 March 2027 | **not stated** | not stated | Gao's new object, 114 detections | "frozen rule", 9 control skies; details not public |
| R. Flanagan, [Zenodo 25143870](https://zenodo.org/records/25143870) | full text | none set | bundles mostly 19.7-20.9 | 54 DPAC bundles are 40 known asteroids; 4 comets also matched | DPAC's bundles |
| GoodBadBitcoin, [skydex](https://skydex.org/gaia-dr4-unmatched-sso-identified) | most of the text, catalogue | none set | about 18.7-20.7 | 68 objects from bundles with 4 or more detections; 8 linked to ground tracklets | DPAC's bundles, joined by orbit fit |
| ClaireBookworm, [GitHub](https://github.com/ClaireBookworm/sci-publications) (`sci/publications/02/0267e5...`) | full text | none set | faint limit 20-21 | 10 known asteroids, 18 not identified; most of the 1,957 look like fixed stars | Gaia's `sso_source` objects of type 5 |
| H. Waikar, [Zenodo 25179740](https://zenodo.org/records/25179740) | full note | known near-Earth objects | not stated | 214 known bodies | predicted positions, not blind |
| H. Waikar, [Zenodo 25036354](https://zenodo.org/records/25036354) | full note | one known object, 46 au | 19.7 | 103 detections of 2026 ED138 | predicted positions, not blind |

The task file's number for Waikar, 25075023, does not exist.

## Does any of them cover 5.5 to 25 au?

**We found no search designed for it. But DPAC's own search reaches part of it.**

- DPAC's limit is 5.4"/h along the scan. With the 148/r rule in `tasks/gaia.md`, that is about 27 au at most. So a Centaur could be among the unmatched bundles.
- It uses 37 of 66 months and does not join distant visits.
- We measured the motion of all 2,549 unmatched bundles: 1,180 move slower than 27"/h. Of these, 198 have 3 or more detections. Many are false: ClaireBookworm found a fixed source at the same place on another date for 53 of 100 random objects.
- GoodBadBitcoin fitted orbits to bundles with 4 or more detections. All fitted distances are under 2.6 au. Bundles with 2 or 3 detections were mostly left out. **They are a cheap check for us, after a fixed-star test.**
- Sharma's rate window reaches about 20 au by the same rule. The paper claims only 25 au and beyond.

Not reachable or not settled:
- Waikar's paper. Its distance range may include ours. This is the main gap.
- GitHub pull request pages (403).

Searched: Zenodo, arXiv, alphaXiv, Consensus, GitHub repository names, skydex, web. Other work may exist.

## Facts about the table

DR4 documentation [25.5.5](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_auxiliary/ssec_dm_onboard_detection_af_xp.html), [25.11.15](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_performance_verification/ssec_dm_onboard_sso_af_detection.html), [19.20.2](https://gea.esac.esa.int/archive/documentation/GDR4/Catalogue_consolidation/chap_cu9val/sec_cu9val_selfun/ssec_cu9val_obd1.html), 22.1.18.

- **Rows:** 154,760,472,468 (22.1.18). Gao and our task file say 134 billion.
- **transit_id:** time in ns = 204800 x ((id >> 17) & 0x3FFFFFFFFFF), on-board time. Field = 1 + ((id >> 15) & 3). CCD row = (id >> 12) & 7. Across-scan pixel = id & 0xFFF.
- **res_ref_time:** the missing fine time, at most 205 microseconds.
- **g_mag:** G = 21 - g_mag/64, so G stops at 21. Codes 5, 9, 13, 18 and 25 never occur.
- **virtual_object_flag:** artificial windows. Fields 3 and 4 are calibration windows, usually empty sky. Flagged rows in fields 1 and 2 are on very bright stars.
- **Positions:** about 0.05" on average, 0.18" at worst (arXiv:2612.06191). Right ascension steps are 0.11" above 256 degrees. Aberration is already removed. Missing for 0.2% of rows.
- **onboard_sso_af_detection:** about 0.05" per axis. `epoch` is sky-mapper time, not the time in transit_id. Unmatched rows have `type = 5`; the column text says 3.
- **Unmatched bundles:** 2,549 with 5,719 rows (our query). Section 12.2.5 says 2,542 and 5,727. `sso_source` has 1,957. 2,163 bundles have only 2 detections.
- **Known issues:** the [ESA page](https://www.cosmos.esa.int/web/gaia/dr4-known-issues) lists none for these two tables.

**Detection probability**
- Simulated stars: near 100% to G 21, before the flux limit (de Bruijne 2015, arXiv:1502.00454, section 7).
- ED138, G 19.7: 103 of 106 passes that fell on a CCD with data.
- Waikar's near-Earth controls: 13,922 of 13,985 "judged" transits; no magnitudes.
- West-Roberts: half depth G 20.45.
- We found no published curve against G for moving objects.

## Second check, 24 December 2026, 16:01 UTC

**Searched 15:57 to 16:01 UTC:** Zenodo, arXiv (340 astro-ph.EP titles, December), alphaXiv, web, skydex front page data (2,355 entries), GitHub repository search, MPC lists and MPECs 2026-X01 to X267, Y01 to Y119.

**At 5 to 30 au:** we found no search of the on-board log aimed at this range. Waikar's distance range is still not public.

**Missed this morning:**
- Waikar, [Zenodo 25177110](https://zenodo.org/records/25177110): 2026 LO4 and 2025 LP, from known orbits, not blind.
- Li, [Zenodo 25460253](https://zenodo.org/records/25460253): possible companion of the known Centaur 2014 NW65, from published epoch astrometry; not a search for new objects (summary read).

Waikar 25074023 still has one version. Gao's repository has one fork; its page shows no Centaur result.

**MPC (lists of 24.53 December):** no Centaur or distant object has Gaia (code 258) as discovery site. No MPEC checked mentions Gaia or has code 258 observations. No listed orbit matches Waikar's object (a 42.0 au, i 41.6 deg).

**Not checked:** full texts, GitHub code, ADS.

**Citations**
- Gaia DR4: Gaia Collaboration 2016 (mission) and 2026 (arXiv:2612.06191), doi:10.57780/esa-da4c46f; [required ESA/DPAC text](https://gea.esac.esa.int/archive/documentation/GDR4/Miscellaneous/sec_credit_and_citation_instructions/).
- DR4 solar system objects: arXiv:2612.04628.
- Gaia FPR: Gaia Collaboration, David et al. 2023, A&A 680, A37, doi:10.1051/0004-6361/202347270; same ESA/DPAC text.
- Horizons/SBDB: "NASA/JPL Solar System Dynamics. Data retrieved on (date). (Page title). https://ssd.jpl.nasa.gov"; for Horizons, papers also cite Giorgini 2015, IAU General Assembly 29, 2256293.
