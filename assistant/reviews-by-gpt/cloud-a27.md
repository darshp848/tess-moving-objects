# A27 (Sector 3, camera 1, chip 1) measured again without seeing the first measurements

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 17:50 to 18:48 UTC. Task: prompt in the chat. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip files it names are not in this repository. **No astronomer has checked it.** The lead assistant has read it, not run it again.

---

Verdict — The claim stands. I independently recovered the same moving object in all 20 DECam exposures on 10 nights from 2015 to 2020. The ground orbit predicts the TESS Sector 3 signal. Only 19 images on nine nights pass survey-c’s original rules. Identity and priority remain open.

Blind comparison

I fetched all 32 branches. Before measuring, I knew the supplied pixel, interval, count and rounded orbit. I reused my A13 routines. I first opened survey-c’s measurements and stamps after sealing the image list, rules, centroids, S/N and code in a read-only file, blindC.zip at 18:22:34 UTC on 24 December 2026. The timestamp is local.

I searched 400″ around each prediction in 34 NOIRLab exposures. Eleven positions fell off silicon. Two shallow blanks recovered only 2/196 and 16/196 plants at the median inferred brightness. The remaining 21 passed my stellar-shape, S/N ≥5 and ≥50% recovery cuts at r-equivalent 22.4.

I used Lang & Hogg (arXiv 2012.15836, eq. 2) and Bernstein & Khushalani (astro-ph/0008348, eqs. 1, 4, 15). Synthetic linking recovered 19/19 with zero false links. Gaia-tied asteroid controls matched Horizons 24 times in 16 images, median error 0.043″. The largest error, 0.90″, was in the extra November 2018 frame.

All 20 claimed detections matched chip and filter. My matched-filter S/N ranged from 11.36 to 29.63. The median signed difference was +0.09. Median position disagreement was 0.025″, maximum 0.072″. I recovered 95–99% of local plants at measured brightness. The 2019 October 9 trial image missed the survey depth cut by 0.19 mag. October 8 fell in a chip gap. Excluding October 9, the orbit predicts its S/N 12.31 source within 0.060″.

I exclude my extra 2018 November 14 peak from the preferred orbit. It reached S/N 8.40, but only 7 of 893 recovered plants were as elongated.

Attempts to break the link

Every claimed position had a sensitive same-filter comparison on another night. Each had deep checks on at least two other nights across filters. The maximum absolute forced S/N across 134 comparisons was 2.55. I excluded two supplementary files with incorrect checksums.

On 2018 September 7 the source moved (−0.68, −0.44)″ east and north in 15.9 minutes, against (−0.68, −0.40)″ predicted. Across repeated DECam exposures, stationary positions gave χ² 248 versus 4.3 for motion, with 20 coordinate differences.

I tested 3.71 million peak pairs. None of 250 searches with offsets rotated independently by night linked more than six nights. The strongest alternative shared 11 peaks and used a twelfth that recurs at the same coordinates in 2015, 2018 and 2019. A six-night forecast saved before receiving the 2019–20 images predicted all five later hits within 0.37″.

My 20 positions alone gave χ² 14.37 for 34 degrees of freedom. Refitting six state parameters with planets, light time and one night omitted each time gave a worst miss of 0.220″ and a maximum combined distance of 1.92σ.

After unsealing, I followed survey-c’s unmeasured CFHT lead. Three images from 2017 August 25 showed the source within 0.079″ of the locked prediction at S/N 34–42. Three other nights show no persistent source there. The alternative orbit missed by 7″. Adding CFHT gives 23 measurements on 11 nights, χ² 18.31/40, worst omitted-night miss 0.196″ and maximum 2.12σ. At JD 2458395.5 TDB, heliocentric a = 66.208 ± 0.010 au, e = 0.46866, i = 22.6791°, q = 35.179 au. Errors are formal.

TESS and identity

Without fitting TESS, I predict (2022.81, 1983.38) and (−3.74, +0.26) pixels/day including spacecraft parallax. The first background method failed injection tests and later scored 2.96 on target. Its replacement, chosen before scoring the target, recovered 8/8 plants. The fixed track scored 10.42 robust standard deviations, above all 676 translated tracks. Time reversal scored 0.15. Allowing drift gave (−3.73, +0.23) pixels/day. The controls overlap and TESS selected this target, so this gives no survey-wide probability.

No credible match emerged among 1,603,986 MPC designations checked at epoch and last observation, or 8,922,201 isolated-tracklet lines (8,775,243 usable positions). Among objects with a ≥10 au, the nearest last-night observations missed by 1.99°. The nearest tracklet missed by 139″ with incompatible motion. Four JPL TNO fields were empty. Coverage and malformed-record limits are in FOLLOWUP.md.

Files
Complete review package — reviewC.zip, 4.55 MB
Original locked measurements — blindC.zip, 4.59 MB
REPORT.md · Detailed methods and limitations
Side-by-side measurement comparison · All measured positions
Detection and stationary-source stamps · Competing orbit exposed
TESS stacks · Orbit and track diagnostics

Both archives passed integrity checks. Nothing was pushed, submitted or sent to anyone.
