# Final review of the files of A11 and A14 by GPT-6.3 Astra (summary by Claude, not its full text)

Task: `tasks/final-review-astra.md` on branch `report-2`. No astronomer has checked this.

Final review by GPT-6.3 Astra (Codex cloud), 25 December 2026. First answer 00:46 UTC: A11 FAIL, only because it could not read the two 2012 CFHT header times itself (archive answered HTTP 503). Second answer about 00:49 UTC: "A11 PASS f1eaf9a75d3b46bb - I would send the file unchanged. Check 4 is complete." The archive still refused it (five tries each), so it used header lines that I had copied for it from the archive's files; it checked the arithmetic, CFHT's shutter and readout documentation and the motion of A11 itself. Even the whole 47 s would move A11 by only 0.023 and 0.037 arcsec.
Its numbers for A11: chi-square 15.84 for 22, largest residual 2.40 sigma, largest movable group 0.87 arcsec. Brightness: 2010 and 2011 images about 0.3 to 0.6 mag brighter than expected (21.64 and 21.89 against 22.2); dropping both leaves the link at 1.22 arcsec.
A14 in the same review: PASS 983484f01605566a, "send as it is, with the explicit doubt that the link depends on two groups of faint detections"; without Pan-STARRS 129 arcsec, without 2021 45 arcsec.
