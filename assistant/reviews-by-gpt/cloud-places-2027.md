# A9 in Sectors 100 and 101: what was covered; honest errors and places for 2027 (second round)

By GPT-6.3 Astra (Codex cloud), 24 December 2026, 16:31 to 17:07 UTC. Task: `tasks/astra/second-round.md`. The text below is Astra's final message as shown in the chat, so tables have lost their lines. The zip files it names are not in this repository yet. **The main session has read this but has not rerun it.** No astronomer has checked it.

---

A9 was covered by both broad searches. For the 95% / 99% regions computed separately by energy sign, the reconstructed Fable joint search covered 100.0% / 100.0% bound and 100.0% / 100.0% unbound after rounding. Lead’s broad v1 set covered 99.91% / 99.90% bound and 99.95% / 99.93% unbound. Its main May-constrained set covered only 33.77% / 32.38% bound and 2.86% / 2.88% unbound. The latest lead result reports a joint S100+101 pass in all three sets, each with zero of 400 shifted controls as high. Fable missed, with a joint score of 4.26.

I counted posterior weight for which one template stayed within one pixel at 49 times per sector, including both ends, allowing only the searched constant offsets. This tests speed and drift as well as position. Lead’s February set covered 30.50% / 29.25% bound and 2.59% / 2.60% unbound. Using the original pooled circles before splitting by sign, Fable’s separate searches covered at least 99.78% and its joint search 100.0%. On those circles the May set covered 35.98% / 32.84% bound and 2.95% / 2.87% unbound. With extra fitted drift, joint 99% coverage fell to 97.71% bound and 99.27% unbound.

The original chains and exact cadence lists were unavailable. The primary reconstruction’s Fable rates agreed within 0.0004 pixel/day and 99% coordinate widths within 1%. Coverage cannot guarantee detection. Fable recovered only four of ten joint injections at 0.15 electron/s. I did not rerun the TESS pixel searches or resolve A9’s energy sign.

2027 observing plan

Eight targets nominally reach r ≤ 22.5 above 30° with the Sun below −18°. Dates below combine the three sites. A2 is worth trying near 3 November. Its predicted minimum of 22.502 is indistinguishable from the limit in practice. Allow several tenths of a magnitude for photometry and phase. A3, A11 and A13 never clear 30° in darkness at Cerro Tololo.

Target Semimajor axis ± 68% half-width (au) Error factor Best r 2 m windows
A1 45.6874 ± 0.0022 2.30× 22.05 Jan 1–Aug 28, Nov 29–Dec 31
A2 33.2804 ± 0.0013 2.45× 22.50 Borderline
A3 39.1830 ± 0.0042 1.20× 22.23 Jan 1–May 5, Aug 15–Dec 31
A4 41.6019 ± 0.0039 1.25× 22.45 Jan 7–Mar 3
A5 47.6190 ± 0.0074 1.11× 21.92 Jan 1–Jun 8, Sep 19–Dec 31
A6 20.2762 ± 0.0021 1.07× 21.73 Jan 1–Jul 3, Oct 24–Dec 31
A7 27.56339 ± 0.00090 1.14× 21.78 Jan 1–May 16, Sep 1–Dec 31
A11 54.333 ± 0.016 1.37× 22.03 Jan 1–Apr 1, Jul 12–Dec 31
A13 68.786 ± 0.010 2.05× 21.94 Jan 1–Jun 11, Sep 20–Dec 31

Factors compare shared-error fits with independent least squares on identical positions. I used systematic ranging, shared offsets and linear phase corrections (arXiv 1504.00025 §2, 1703.03479 §3, 2611.18452 §§2.6–2.7, 2303.08643 Eq. 3). The synthetic 95% ellipse contained 94.95%. All 114 predictions for 2014 WB509 agreed with Horizons within 0.000008″. Its ZTF stack missed center by 0.53″.

Nine of eleven candidate ZTF stacks passed. A6 failed in 2020 and lacked enough images in 2022. Adding accepted seasons reduced maximum 95% semiaxes from 71″ to 1.86″ for A6, 347″ to 1.32″ for A11 and 32″ to 1.87″ for A13. Omitting A4’s January 2024 night or A6’s December 2025 tracklet shifted predictions by up to 7.33″ or 7.03″ respectively.

Use results/places.csv for 1,026 pointings, results/Dates.md for site windows and results/elements.csv for all intervals. The positions refer to 07:00 UTC at McDonald, 05:00 at Cerro Tololo and 10:00 at Maunakea. Use the sky rates to adjust to exposure time. Errors assume correct links and shared-noise scales. Actual recovery rates, weather and moonlight remain untested. No astronomer checked this analysis.

Downloads
places.zip — 679 KB, complete second round without images.
orbits_small.zip — 1.12 MB, first round without posterior samples or images.
REPORT.md — full text reproduced above.

Both archives passed integrity and checksum verification. The clean replay reproduced the numerical tables byte for byte. Nothing was pushed and nobody was contacted.
