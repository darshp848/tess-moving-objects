# What others do better (24 December 2026, searched 16:50 to 17:02 UTC)

**Answer.** Nothing I found clearly beats the core method on a 4-core machine. Three ideas deserve a test, in this order: a learned classifier for weak peaks, single-night ZTF stacks, and a Gaia star model for the slow range. A fourth, spatial whitening, I tested here: no gain.

## Worth a test

**1. Classifier for peaks at z 6.5 to 7.5.**
- Fraser et al. cut false candidates 500 to 1000 times with an ensemble of small ResNets, and lost about 0.2 mag. A JWST search with a similar network also lost about 0.2 mag.
- Do not expect that factor here: our lists have already passed cuts. But in `pooled.json` the 107 fast fields hold 3,091 reversed peaks over 6.5 and 40 over 7.5. A Gaussian tail would leave 2 to 3. So most reversed peaks over 7.5 are probably not plain noise (a wrong noise scale could explain part of it).
- Training set: reversed peaks as "false", blind-recovered injections as "true". Split by field, never by peak. The forward excess must not be used for training.
- Start with numbers already saved (segments, local noise, speed, place) and a small tree or logistic model. `torch` and `sklearn` are not installed. Stamps need cubes, which are gone for finished fields.
- Suggested rule: on unseen fields, remove at least half of the reversed peaks over 6.5 and lose at most 2% of the injections. Only single cuts were tried so far (tests 25, 32, 40).

**2. ZTF stacks of one night.**
- Jongma searched 327 field-nights and reached V about 22.2 (50%, planted sources) per discovery night. The Neptune Trojan he found had 46 to 48 exposures on each of three nights.
- `followup.ztf_stack` keeps at most 4 images per night and filter. That is right for long stacks, but a night with 40 or more exposures could show an object alone, as the list of objects asks.
- Keep the control regions, and also stack at a fixed sky place, as he did, to expose star residues. Test first on known objects of r 21 to 22.

**3. Gaia star model (TGLC) before the components, slow range only.**
- Han et al. (2026 ED138): 1.5 to 2.7 times less scatter than a running median alone.
- **The 0.65 mag in `LITERATURE.md` should not be expected here.** I opened Walton's files: 84 injections in one 120 x 80 px cutout, 12 per brightness, and the baseline was a donut template plus 12 components. Our baseline is splines plus components. Our limits (V 21.98 and 22.15) are already fainter, though fields and thresholds differ.
- The likely place for a gain is 1 to 2.2 px/day, where only 25 to 28% of the flux survives (test 16).
- Suggested rule: injections gain 10% in median S/N in one crowded and one sparse block.

## Tested here: whitening (drop)
Exoplanet imaging gains by modelling noise that is correlated between pixels. Our filter assumes independent pixels, so I measured it: S5 1-4, six blocks of 128 px, noise model learned on three quarters of the sector and used on the fourth.
- Neighbouring pixels correlate by only 0.03 to 0.07 (fast) and 0.07 to 0.13 (slow).
- S/N relative to now: 0.96 to 1.00 (fast), 0.87 to 0.96 (slow).
- Random tracks beyond 4 sigma fell from 382 to 87 (fast) and from 179 to 65 (slow) with the half-local model. One block gave nearly half of them, tracks overlap, and my baseline left out the removal of bad bins: a hint, not a result.
- Noise only: no injections, no blind search. Script: `code/whiten2.py` beside this report.

## Already here, or no use
- **Faster sums (FaXT, FST):** the grid stage takes about a minute per 16 tiles. Loading is the slow part.
- **HelioLinC, THOR:** made for many short detections over about two weeks. We have few tracks with measured motion; `linkall` fits that better.
- **Stacking all sectors on one orbit (heliostack):** the number of trials grows as about the cube of the time span. The forced third-sector stack is the affordable form.
- **Weaker partners in links:** Han et al. accept a partner down to local S/N 5.5 if the other is over 6.5. Below 6.5 their control predicts 4.3 chance links, and they found none. Little to gain.

## Limits
Papers were opened as full text, but mostly read by section and word search, not end to end. Not opened: the original PACO paper (A&A site refused, 403) and Lang & Hogg 2026. Alexandersen et al. 2026 was not opened again; see `LITERATURE.md`. No public code found for heliostack, YOSO or the Zhang pipeline (search not exhaustive). No outside code was run.

## Table
Hours are guesses for an agent on this machine, computing included.

| Method | Gain in their test | Data, place | Code, licence | Hours (guess) | Here |
|---|---|---|---|---|---|
| ResNet vetting, Fraser 2024 (2407.21142; review 2405.06148) | 500-1000x fewer false; -0.2 mag | Subaru HSC, Sect. 3.3 | network code not found; `fraserw/pkbmod` is the stacker, GPL-3 | 1 (saved numbers), 3+ (stamps) | **test 1st** |
| ResNet vetting, JWST 2026 (2609.09044) | over 1 million to about 50,000; -0.2 mag | NIRCam, Sect. 4.2 | as above | - | supports 1st |
| KBMOD stamps in Hyrax (2605.18959) | removes 72%; keeps 95.2% of injections | DECam DEEP, KBMOD section | Hyrax MIT; KBMOD BSD-2, search built for GPU | 3+ | same idea |
| CNNs with reversed null, Napier 2024 (2309.09478) | spurious sources cut about 1000x | DECam DEEP, Sect. 4 | not found | - | same idea |
| One-night ZTF stacks, Jongma 2026 (2611.16046) | V 22.2 at 50% | 3,640 sq deg, Sect. 2 | data released; no search code seen in what I read | 0.5-1 | **test 2nd** |
| TGLC (2301.03704); ED138 (2610.40106) | scatter 1.5-2.7x lower than median alone; weights from noise under the source 1.3-1.9x (we already weight) | TESS, 5 sectors, Sect. 2 | MIT | 2-4 | **test 3rd** |
| Walton, Zenodo 25174859 | V50 21.33 against 20.68 | S19 1-4, 84 injections, `src/pipeline.py` | MIT | - | see above |
| Whitening (2611.14479; PACO in 2305.08766) | true detections at 0.5% false: 0.86 against 0.49 for PCA (synthetic) | SPHERE, Table I | not found | done | **drop** |
| FaXT, Nguyen 2024 (AJ 167, 113) | 90 s against 80 min; over 40% to V 21 | simulation; TESS S5 1-4 | not found | 3 | no need |
| FST, Zhai 2026 (2610.37594) | N/2 times faster than brute force, little memory | simulation, ZTF, Sects. 2-3 | MIT | 2 | no need |
| Gradient search, Zhang 2025 (AJ 170, 187) | 71.6% at V < 21; 15 h per CCD, 128 frames | TESS S5 1-4, Sect. 5 | not found | - | no |
| Catalogue stacking (2509.26279) | 30x faster, -0.25 mag | DECam, Table 3 | `find-asteroids`, MIT | 3 | no, costs depth |
| heliostack, Napier 2026 (2604.16731) | about 0.2 mag deeper, 2 new objects | HST, 15 days, Sect. 3 | not found | - | no, GPU |
| Multi-year stacking (2509.25428) | 3 to 4 mag below one image (forecast) | ZTF, Sects. 7-8 | not found | - | known orbits only |
| YOSO (2605.06913) | 0.88 mag **shallower** than KBMOD, few false | DECam, Table 2 | not found | - | no |
| W-Net, Powell 2026 (2605.12391) | V50 19.6-21.1; about 6,000 GPU hours | TESS S1-26, Table 3 | `tess-asteroid-ml`: no licence file | - | no, GPU |
| Stray light, BEAM (2612.10087) | star scatter 36% lower than Nebuliser | TESS S30 cam 3, Table 1 | `daniel-muthukrishna/BEAM`, MIT | - | no: bad bins are dropped |
| TESSreduce (2111.15006) | straps treated as a factor, not an offset; no mover test seen | TESS, Sect. 3 | MIT | 1-2 | low; splines take most of it |
| THOR (2105.01056) | 97.4% of findable objects | ZTF, 2 weeks, abstract | BSD-3 | 4 | no |
| HelioLinC (1805.02638) | N log N instead of N cubed | tracklets, Sect. 3.2 | `heliolinx` on PyPI, BSD-3 | 3 | no |
| OrbitSift (2612.01499) | links 15 of 18 known; 0.30 false per sq deg | DECam catalogue, abstract | PyPI, BSD-3 | 1-2 | maybe, as a second check of archive nights |
| Synthetic tracking, Burdanov 2023, 2025 (2303.07293, 2502.01744) | V 23.8 from 1 m telescopes; 139 unknown asteroids with JWST | SPECULOOS; JWST | wraps Tycho Tracker, GPU | - | no |
| Sorcha (2506.02804) | survey simulator, no detection gain | LSST | GPL-3 | 4+ | later, for population limits |
