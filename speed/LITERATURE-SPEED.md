# Faster shift-and-stack: papers and code, 2017 to 2026

Looked up 24 December 2026, 16:50 to 16:56 UTC. Nothing heavy was run here. The repository was only read (`search/stack.c`, `stack.py`, `geom.py`, `clean.py`, `load.py`).

How to read this:
- **Paper** = a number from the paper. **Own estimate** = my arithmetic, not measured on our data, not in any paper.
- "Opened" = I read pages of the full text (often the relevant pages, not every page). "Abstract" = summary only.

## Short answer
1. Our code already does the main thing the papers propose (shared partial sums). Its rate is of the same order as the published GPU codes (table at the end of this section). Do not expect another factor of 10 with the same result.
2. Three ideas fit level 2 of `search2`: stop a track early when half its sum is hopeless; share sums of segment pairs or fours (a third level); run a first pass in 8 bits with an exact 16-bit check. Together perhaps a factor 2 to 4 on level 2 (own estimate).
3. The search is 30% of the time (`tasks/efficiency.md`). So overlap of loading with computing comes first. No paper is needed for that.
4. Randomized SVD does **not** look useful for our blocks (own count below).
5. The TESS cubes on S3 are **twice** as large as the frames. Do not switch to them for loading.

**Rates, in tracks x pixels x frames per second** (computed by me from the numbers in each paper; the work differs, so this is a rough comparison only)

| Code | Hardware | Rate |
|---|---|---|
| Heinze 2015, clipped median | 32-core desktop | 2.3e8 |
| Nguyen 2024 direct / FaXT, N=256 | one run on a Xeon 8260 node | 2.3e8 / 1.2e10 |
| Zhai & Zhai 2026 FST, 64 frames | one thread, Apple M3 Max, Python | about 1.7e9 |
| KBMOD 2019 | one consumer GPU | 4.2e10 |
| Han 2026, 3 h bins | H200 GPU | about 1e11 (I assumed 200 bins) |
| STU 0.7, 2025 | one GPU | 2.4e12 |
| Ours, fast range, both ways in 200 s | 4 cores | 2.5e11 for 1e4 tracks per tile, 2.5e12 for 1e5 |

## Most useful items

### 1. Early stopping ("pruning")
**Kumar & Zackay 2026**, "Coherent Signal Detection with Pruning I", arXiv:2607.07700. Opened.
- Where: Section 2 with Fig. 1 (idea), Section 5.4 with Eqs. 62 to 67 and Figs. 8 and 9 (thresholds, dynamic programming), Section 5.3.1 (re-sum the survivors exactly).
- Gain: about 1e9 fewer evaluations than their own unpruned tree, 80 to 95% detection near the threshold. Pulsar searches with up to 10 dimensions. **Our gain will be far smaller**: we have few dimensions.
- Warning from the paper: a threshold that follows the expected growth exactly keeps only about 5% of real signals after 127 stages. Use few stages and loose cuts.
- Code: LOKI, C++20 with OpenMP and CUDA, github.com/pravirkr/loki, and pyloki. Both MIT (licence files read).
- **Here:** level 2. Sum 8 of 16 segments, test, and add the other 8 only where a pixel in the 32-pixel vector passes. Refinement already plays the part of the exact re-sum.

Own estimate for constant brightness, white noise, equal weights, given the final grid S/N:

| Test after | Cut | Lost at final 6.0 | Lost at final 6.5 | Noise pixels kept | 32-pixel vectors kept, at most |
|---|---|---|---|---|---|
| 8 of 16 | 2.0 | 0.08% | 0.01% | 2.3% | 52% |
| 8 of 16 | 2.5 | 0.7% | 0.15% | 0.6% | 18% |
| 10 of 16 | 2.5 | 0.01% | under 0.01% | 0.6% | 18% |
| 12 of 16 | 3.0 | under 0.01% | under 0.01% | 0.13% | 4% |

With 10 of 16 and a cut of 2.5 the additions fall from 16 to at most about 11. With 8 and 2.5, to at most about 9.5.

Three traps in our code:
- **Order.** Take alternate segments first (0, 2, 4, ...), not the first half of the sector. Otherwise an object seen only in the second half is lost.
- **Variance.** `search2` tests the numerator against `floor*sqrt(dmin)`, and `dmin` is a quarter of a high percentile. So the present test is about S/N 3 for a normal pixel. A half-way test built the same way would stop almost nothing. It needs a local variance, for example a sum of the D cube at quarter resolution, which costs about 1/16.
- It is not identical to the full search. It needs the pass line of `SPEED.md`, and planted objects with gaps and with changing brightness.

### 2. Sharing sums between arbitrary tracks
**Gupta et al. 2024**, "Efficient Summation of Arbitrary Masks (ESAM)", arXiv:2412.10678. Opened.
- Where: Section 2.1 and Listings 2 to 5 (tree with lookup tables, each partial sum stored once), Section 2.2 and Listing 6 (leave out a new track if existing ones already recover it to 90%), Figs. 6 to 9.
- Gain: more than 10 times fewer **operations** than brute force, with the **same** S/N; 256 channels, about 1000 trials, simulated radio pulses. They give counts, not run times.
- Code: Python reference, github.com/vivgastro/ESAM. I found no licence. Take the idea, not the code.
- **Here:** the method for curved orbits. FDMT, FaXT and FST assume fixed or straight curves; ESAM does not. For each pair of neighbouring segments make the key (cell of segment 1, cell of segment 2, integer offset between them). Count the unique keys. If they are far fewer than the tracks, add a level between 1 and 2. The integer sums stay **bit-identical** as long as nothing saturates.
- Own estimate: 8 instead of 16 additions per track, plus the cost of the pair sums. The count can be done on `plan()` output in seconds. Do that before writing C. Build pair sums in strips of 8 rows, or memory traffic eats the gain.
- Listing 6 also gives a way to thin the orbit list by measured loss.

### 3. Small integers and dot-product instructions
**Stanescu et al. 2025**, STU 0.7, abstract EPSC-DPS2025-1403; full paper A&A 704 (2025), aa53973-25. Abstract opened. The journal page refused access (HTTP 403), so I have **not** read the paper.
- Gain: 1700 to 2400 GPix/s from using small-integer dot-product instructions for co-adding. One GPU, INT and KASI images. Several rejection steps, cheap ones first; details not in the abstract.
- Code: no link to STU found. The base library is Umbrella2 (Stanescu & Vaduvescu 2021, arXiv:2008.04724); licence not checked.
- **Here:** this machine has AVX512-VNNI and AMX-int8 (seen in `/proc/cpuinfo`). They could speed level 1, where whole runs of bins are added. The data must be interleaved by time, and runs of bins with the same integer shift help. More promising for level 2 is the plain 8-bit pass below.

**Zackay & Ofek 2017** (ApJ 835, 11; journal reference from memory), "FDMT", arXiv:1411.5373. Opened (2014 version).
- Where: Section 4, Eqs. 13 to 15, Algorithm 1, complexity Eq. 28; Section 6 and Table 2: packs five 12-bit sums into one 64-bit word.
- Gain: 3.5 s on one desktop CPU against 2.1 to 4.8 s for older GPU brute force on a five times smaller problem.
- Code: Python and MATLAB, linked in the paper. Licence not seen.
- **Here:** same two lessons, reuse and narrow numbers.

Own proposal from these two: scale level-1 sums to int8 (about 4 units per sigma) and add with saturation, 64 pixels per instruction instead of 32 and half the memory traffic. Rounding costs about 0.3% in S/N. At 16 segments and S/N 6 the sum is about 96, below 127. Set the cut a little low, then repeat the vectors that pass in int16. The variance trap of item 1 applies here too. Intermediate saturation can distort very bright tracks; they must always go to the int16 check.

### 4. Tree sums with little memory
**Zhai & Zhai 2026**, "Fast Synthetic Tracking (FST)", arXiv:2610.37594. Opened in full.
- Where: Section 2.2 (binary digits of the velocity, nested loops), Fig. 1; Section 3.1, Table 1, Figs. 3 and 4 (tracking error and S/N loss); Appendix.
- Gain: theory N/2 over brute force, with memory of about twice the cube instead of N times. Measured: 620 s for 1000 x 1000 x 64, one thread of an M3 Max. No timed brute-force run in the paper. Added tracking error: RMS sqrt(log2 N + 2)/(4 sqrt 3), so about 0.48 pixel for 512 frames.
- Tested on simulations and on 128 ZTF frames.
- Code: github.com/ajzhai/fast-synthetic-tracking, Python, MIT (licence file read).
- **Here:** the loop order is the useful part. Go depth-first through velocity: coarse cell outside, fine cell inside, keep only the current branch. That is our Z-order, made strict, and it would shrink the level-1 buffer. The rounding error is too large for a PSF of sigma about 0.8 pixel. Round from the true orbit at each level instead.

**Nguyen et al. 2024**, "Efficient Search and Detection of Faint Moving Objects in Image Data (FaXT)", AJ 167, 113, doi 10.3847/1538-3881/ad20e0. Opened. **TESS data.**
- Where: Section 2, Eqs. 3 to 7, Fig. 1; Section 3, Fig. 3; Table 2 (run times); Section 5 item 3 (shift the cube by a reference velocity first).
- Gain: 90 s against 80 min for a 256-cube, with nearly the same detection rate. TESS Sector 5, 512 frames: 20 s for the transform but 200 s for detection, on 64 nodes.
- Code: no link found.
- **Here:** two lessons. After the sums are fast, peak finding and loading dominate. And the straight-track tree works within one segment, or after subtracting a reference orbit per distance bin. A sector-long curved track needs item 2.

### 5. Fewer orbits for the same loss
**Geringer-Sameth, Golovich & Iwabuchi 2025**, "Multi-year stacking searches", arXiv:2509.25428. Opened.
- Where: Eqs. 7 to 9 and 20 to 22 (metric: expected S/N loss between two orbits), Eqs. 32 to 35 (number of orbits needed), Section 6 (straight motion), Section 8.1 and Fig. 10 (short stacks first, or blurred images).
- Gain: number of orbits grows as T^3 to T^4, S/N only as sqrt(T); orbits scale as PSF^-4 for straight motion. Predicted loss checked on Sedna: 10% predicted, 9.3% found. A theory with checks, not a speed test.
- Code: no link seen in the pages I read.
- **Here:** `geom.tracks()`. Our lattice (dv 0.14, 25 days, sigma 0.8) gives by their formula a loss of about 18% at a cell corner and 7% on average, before pixel rounding (own estimate). So the grid is not too fine; making it coarser costs depth. A **hexagonal** velocity lattice covers the plane with the same worst loss and 23% fewer points (standard geometry). Check also for near-duplicate tracks between distance bins, where velocities are merged only by rounding.
- A coarse full-sector pass with double steps would lose about 55% at the corner. A coarse pass over half the time span is safer, because there the allowed step is twice as large.

**Heinze, Metchev & Trollo 2015**, AJ 150, 125, arXiv:1508.01599. Opened. Eq. 4 is the older spacing rule. 50 days on 32 cores for 1.0e15 pixel-vectors, with clipped medians and nearest-pixel shifts.

### 6. Memory traffic, not arithmetic, is the limit
**Novotny et al. 2023**, "Accelerating Dedispersion using Many-Core Architectures", ApJS, arXiv:2311.05341. Opened.
- Where: Section 2 Eq. 5 (work per byte), Section 3 with Algorithm 2 and Figs. 2 and 3 (blocks in track, time and channel; tune all three), Section 4 (two 8-bit samples in one 32-bit word).
- Gain: 2 to 15 times over another CPU code (Amber), about 0.31 Tflop/s on a 20-core Xeon Gold 6230; GPU at least 3.4 to 10 times over others. Simulated radio data.
- Code: AstroAccelerate, GPL v3. Do not copy it into code under another licence.
- **Here:** level 2 reads 16 different level-1 boxes per track. Process groups of 32 to 128 neighbouring tracks on one strip so that all their boxes fit in L2 (2 MB per core here). Tune strip height, group size and number of segments together. Exact same result.

### 7. Star model on time bins, not on frames
**Han et al. 2026**, "Eleven Trans-Neptunian Objects and Eight Candidates Discovered by TESS", arXiv:2611.18452. Opened.
- Where: Section 2.1 and 2.2.
- Gain: fitting stars to 3 h averages instead of every frame changes the noise by only 0.3% and needs 6 to 54 times fewer fits. About 11,500 velocities, 90 s per CCD on an H200.
- Code: the search code is not linked in the pages I read. The star model TGLC is public (Han & Brandt 2023); licence not checked.
- **Here:** cleaning already works on bins. Loading does not: `one_bin` computes a smooth background for **every frame**. Sum the frames of a bin first, then one background per bin: 2 to 6 times fewer median filters. Keep a cheap per-frame noise value to reject bad frames. This changes the numbers slightly, so test it.

### 8. Reject bad tracks inside the loop
**Smotherman et al. 2021**, "Sifting Through the Static", AJ 162, 245, arXiv:2109.03296. Opened (Section 3).
- Where: Section 3.1, 3.2 and Figs. 2 and 3.
- Gain: filtering inside the GPU search is about 10% faster than the same filter on 30 CPU cores, and returns more valid tracks. Data handover improved by up to 300%. DECam images.
- KBMOD: github.com/dirac-institute/kbmod, BSD 2-clause. Release notes: 8- or 16-bit images on the GPU since 1.0.0 (2023).
- **Whidden et al. 2019**, AJ 157, 119, arXiv:1901.02492. Opened. Section 2.3: numerator and variance interleaved in memory, 2.4e-11 s per image and track.
- **Here:** a consistency test over 4 groups of segments, only for pixels above the floor, would cut the peaks that go to refinement. It must be the same test as now, only earlier. Useful only if refinement takes a real share of the search. Measure that first.

## Items that help less, or not

| Item | Opened? | Why not first |
|---|---|---|
| Halko, Martinsson & Tropp 2011, randomized SVD, arXiv:0909.4061, Sections 1.6, 4.5, 6 | yes | Pays off when both sides of the matrix are large. Ours has about 600 bins x 17,400 pixels and 32 components. Own count per pass: Gram matrix about 6 Gflop; randomized with 2 power steps about 5 Gflop. No real gain. Cheaper: Gram matrix from every second pixel (half the work), and ask the eigen-solver for the top 32 only. Both change results slightly; test them |
| Stetzler et al. 2025, stacking of faint detections, arXiv:2509.26279, Table 3, Figs. 14 and 15; find-asteroids, MIT | yes | 31 times faster on DECam but 0.25 mag shallower. Not the same result. Objects at S/N 0.3 per bin would hardly appear in any list |
| Napier et al. 2026, heliostack, arXiv:2604.16731, Sections 2 and 3.3 | yes | Moves whole images with one perspective transform per orbit. 1118 HST images, 1.1 million orbits, a few hundred H200 hours. Good for long spans on a GPU. We already use fixed shifts per tile. No code link seen |
| Golovich et al. 2025, arXiv:2503.08854, Section 3.1 | yes | Supercomputer and SSD design for years of ZTF. Storing images in 32 x 32 tiles cut SSD reads about 5 times; may help `direct()` in refinement, which reads single pixels |
| Rice & Laughlin 2020, arXiv:2010.13791, Section 3 | yes | 1 to 3 h per 256-pixel tile on one CPU, 7 to 8 h with PCA (2000 nearest pixels, 3 components, for each pixel). Our block PCA is already much cheaper |
| Burdanov et al. 2023, Tycho Tracker, arXiv:2303.07293, Section 2.3 | yes | Time grows as the square of the number of images. Commercial program. Advice: bin images for slow objects. We do |
| Nir, Zackay & Ofek 2018, arXiv:1806.04204, Section 3 | yes | Streaks in single images. The fast Radon transform is the 2-D parent of FaXT. MATLAB, C++ and Python code; licence file not read |
| "3-D multiscale discrete Radon and John transforms" 2025, arXiv:2501.13664 | in part | Lines and planes through a cube with integers only. The quoted 16 ms on an i9 is for planes in a 128-cube, not lines. Straight tracks only |
| Powell et al. 2026, neural network on TESS, arXiv:2605.12391, Section 7 | yes | About 6000 GPU hours for 26 sectors, half of the asteroids found at V about 21 (at 10% pixel precision). Uses 32 h windows. Slower and shallower than ours for slow objects |
| Pandey et al. 2026, YOSO, arXiv:2605.06913 | in part | Detection by a trained network on motion-filtered stacks. No timing against shift-and-stack found in my text search |
| Fraser et al. 2024, New Horizons Subaru survey, arXiv:2407.21142, Section 3.2 | in part | KBMOD cut stacking from days to hours per chip. Only 35 rates x 15 angles |
| Alexandersen, Holman & Payne 2026, PSJ 7, 192 | figure captions only | Template with a hole in time. A cleaning method, not a speed-up |

## Reading TESS from S3
- Checked by listing one object: `tess/public/mast/tess-s0019-1-2-cube.fits` is **41.0 GB**. The frames of the same CCD need about 21 GB with our 18 MB ranges. The cube holds flux and error together. Reading it for a whole CCD doubles the traffic.
- The 18 MB range is already close to the smallest possible: 2078 x 2136 x 4 bytes is 17.8 MB.
- Present speed: about 21 GB in 144 s, or 145 MB/s. I do not know if network or CPU limits it. `grab` and `smooth_bg` run in the same processes as the download, so measure them apart.
- I found no paper on faster streaming of frames. Overlapping the next field's download with the present field's computing is plain engineering.

## Reversed search from the same partial sums?
I found no paper on this. From the code: the reversed tracks have the opposite sign of velocity, so they fall in other level-1 cells. Nothing is shared except near zero speed. What **can** be shared is the compact copy of the tile and the track plan.

## Order I would try

| Step | Idea | From | Same result? | Gain on that step (own estimate) |
|---|---|---|---|---|
| whole run | download next field while computing | none | identical | up to the load time, 26% of the total |
| load | background once per bin | Han 2026 | nearly | 2 to 6 times fewer median filters |
| search, level 2 | group tracks to fit L2 cache | Novotny 2023 | identical | unknown, measure |
| search, level 2 | count unique segment pairs, then add a level | ESAM 2024 | identical | up to 1.5 to 2 |
| search, level 2 | stop after 8 to 12 segments, alternate order | Kumar & Zackay 2026 | tiny known loss | 1.4 to 1.7 |
| search, level 2 | int8 first pass, int16 check | FDMT, STU | nearly, with a margin | up to 2 |
| search, grid | hexagonal velocity lattice | metric of Geringer-Sameth 2025 | other grid, same worst loss | 1.3 |
| clean | Gram from half the pixels, top 32 eigenvectors only | own count | nearly | small to 1.5; profile first |

The gains do not multiply fully. Early stopping and a third level compete for the same additions.

**On a GPU:** no public code does curved bound orbits, about 600 bins and shared sums together, as far as I found. The best starting point is our own two-level sum in CUDA with int8 input. Han 2026 (90 s per CCD, slow range) is the published reference.

## Searched on 24 December 2026, and not found
Routes: alphaXiv search (arXiv full text), web search, arXiv, GitHub, one conference page, KBMOD documentation. Not searched: ADS, Google Scholar, patents, tracking literature outside astronomy.

- A paper that uses FDMT under that name for asteroids or TNOs. FaXT and FST are the equivalents.
- A tree or fast transform for **curved** bound orbits in image cubes.
- A shift-and-stack search with statistical early stopping. The idea appears as a suggestion in arXiv:2509.25428 Section 8.1, and STU reports rejection steps.
- A 2022 to 2026 paper on KBMOD's algorithm or speed. Its README still names 2019 and 2021 as the papers to cite.
- Any AVX-512 or CPU-tuned shift-and-stack paper for moving objects.
- A paper on AVX-512 tree dedispersion from CHIME or CHORD.
- Randomized SVD or cotrending vectors used to make a TESS moving-object search faster.
- A separate "tensor" tracking paper by Nguyen; FaXT is the paper found.
- Public code for FaXT, STU, heliostack or the Han 2026 search.
- HelioLinC was left out: it links detections and does not add pixels.

"Not found" means only that these searches did not show it.
