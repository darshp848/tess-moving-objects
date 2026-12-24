# Review of thirteen branches

By GPT-6.3 Astra (Codex), 24 December 2026, about 12:30 to 14:00 UTC, read-only. **No astronomer has checked it.** It was held back until the second review of A9 (branch `fable-s11`) was finished, so that the two would not influence each other. It describes the files as they were then. Several points have been corrected since, and some records have been replaced: see `FINDINGS.md` and `CORRECTIONS.md` on branch `checker`.

---

## Independent review — 24 December 2026, since 12:30 UTC

I reviewed the 13 requested remote-tracking branches locally, read-only. I excluded the four previously reviewed subjects. Commit history establishes when a rule became independently auditable. It cannot establish when somebody first opened an image.

| Branch | Commit | File | What is wrong | Certainty | Smallest fix |
|---|---|---|---|---|---|
| survey-c | `ffce0be`, `252ded7` | `s0030_794_1341_rules.txt` | S30 Rule 1 and its result first appear together. Rule 5 and both 2014 DECam results also appear together. `git log -S` confirms both cases. | Certain | Qualify the ground confirmation. Test two untouched nights under a separately committed rule. |
| survey-e | `3bef729` | `s0018_867_1974.md` | S18 claims 486 ZTF images. Its five stages sum to **476**. The DECam rule was borrowed after being specified for different peaks. The record still contains `CONTROL_S18`. | Certain | Reconcile the ten images, supply the controls and distinguish the seasonal ZTF tests from the retrospective DECam check. |
| survey-e | `4128157`, `abdf0b5` | `s0018_1_3_rules.txt` | Deciding windows were 111–470 and 471–840 days. Results say 200–470 and 560–840. The reason for the missing intervals is undocumented. | Certain | Show the exposure lists and whether those intervals contained usable images. |
| linker | `0f32e10` | `PROTOCOL-P.md`, `LINKS.md` | `git log -S` finds both the 3,329,130-pair result and the new `c3 < 0.01` rule in this commit. Version 3 was designed after seeing version 2. This is disclosed. | Certain | Retain version 2 verdicts and validate version 3 on fresh fields. |
| known-desk | `e8d1d2c` | `KNOWN.csv` | Both S11 **1-3** and S39 1-4 remain unnamed despite survey-e's `dc5377f` identification with 2025 MT437. Its geocentric positions agree within about 1″ at three matched dates in 2025. | Likely | Add the later joint-orbit identification, preserving the original blind miss. |
| linker | `0f32e10` | `LINKS.md` | The same MT437 pair remains in the unidentified table. S17/S43 also appears four times through overlapping speed ranges. | Certain | Update identities and report unique physical pairs alongside search combinations. |
| gaia | `89ba6a3`, `b1a6aa5` | `STATUS-GAIA.md` | Highest unnamed score is **25.3**, not 13.4. The latter requires χ² below 1.8. The protocol corrects this but the status still does not. | Certain | Copy the correction into the headline results. |
| survey-b | `2b05b77` | `s0017_1_4_1315_548_arc.json` | Two empirical probabilities are stored as zero from 300 controls. The written combined-window criterion is also missing from the reported statistics. | Certain | Report 1/301 for each maximum and publish the combined test. |
| archive-hunt | `52f4b9e`, `2eb6573` | `RULES.txt`, `peak4_single_nights.md` | Removing McDonald after inspecting the anomalous block changes the LCO test. The star-mask correction also reduces one night's controls from 30/600 to 3/600 after inspection. | Certain | Label both revised analyses retrospective and retain original results beside them. |
| lead | `3e88c0a` | `masktest_rule.md` | “The reason is right” overstates one field selected for its largest excess. Signal retention was untested. | Likely | Say faint asteroids explain most of this field's low-threshold excess. |
| survey-n | `a2d52ab` | `SURVEY-N.md` | “Probably” TNO-3 relies on field and distance despite no published position in the cited comparison. | Possible | Cite the linker's subsequent orbital comparison or retain “possible match.” |

## Three findings that matter most

1. **S30 has a broken audit trail for its ground confirmation.** The evidence for GCT0088 is strong. The two 2014 nights lack independently verifiable advance registration.
2. **S18 needs reconciliation before an unqualified confirmation.** Its deciding ZTF tests have encouraging results, but the exposure totals, windows and ground-rule provenance need resolving.
3. **The survey-wide chance rate matters more than individual link probabilities.** Version 2 finds 15 links below 0.05 against 4.5–6.7 expected false links. Under a Poisson approximation, the chance of at least one false link is **98.9–99.9%**. That does not assign those odds to any particular object.

## Checked and found correct

- **Lead:** the mask rule precedes its result (`fbda197`). Forward-minus-reversed excess falls from 21 to 3 overall and 16 to 3 above 14 px/day at z ≥ 6.5.
- **Archive-hunt:** 31−13 = 18 usable Pan-STARRS nights, plus 32 ZTF nights. Five plus two pass. Across 50 independent 1% tests, at least one pass would occur 39.5% of the time. Actual rates vary.
- **Fable-followup-2:** S28's rule precedes the result. Null counts average 2, and the observed motion residuals are 0.65″ and 0.79″. “No decision” is correct.
- **Fable-review:** recounting `table.csv` reproduces 28 fast runs, 35/8 unexplained forward/reversed peaks and 31 slow runs with 20/6.
- **Survey-B:** 9.25 and 6.47 exceed controls of 5.97 and 3.43. Two independent maximum tests give approximately 0.66% for either passing.
- **Survey-C:** the initial DECam Rule 3 precedes its result. The two nested ZTF searches are explicitly acknowledged.
- **Survey-E:** both deciding ZTF results follow the initial rule. The 2018 DECam offsets are all below 0.5″.
- **Survey-M/N:** recomputed fast totals at 6.5 are 201/96 and 143/109 respectively. Slow totals are 25/15 and 26/17.
- **Known-desk:** 318 matches, 75 weak and 481 unnamed. P9c0002 is correctly flagged.
- **Gaia:** 534 pass, 1,752 without the distance cut, 1,593 JPL matches and 159 other tagged bodies.
- **Gaia-B:** 1,174 + 68 = 1,242. R3's estimated chance fraction is 96.7%.

**Limits:** I did not exhaustively inspect every commit, rerun orbit fits, independently propagate every catalogue entry, inspect pixels, or establish exact correlated trial probabilities. The catalogue comparison and rule-history searches were targeted. No files were changed.
