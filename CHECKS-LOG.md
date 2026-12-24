# Checks log (session "checks", branch `checks`)

*Written by an AI session (Claude). No astronomer has checked it. Times are UTC, 24 December 2026, from the machine's clock. Newest round first, under "To correct now".*

## To correct now

**C1. A personal detail is in the public repository** (row 11). A local Windows path holding the owner's first name is at line 5 of `tools/known_check3.py` and `tools/yq142_check.py`, on: archive-hunt, asteroid-control, chip-gap, fable-followup, fable-followup-2, fable-review, fable-s11, identity-2, known-desk, lead, linker, methods, speed, survey-h, survey-j, survey-m, survey-n, three-sector, wider (20 branches in all; survey-d holds only the first file). It is also in the history (commits dcc0681, 6b5fa6a). Not on `main`. The path is also a local path, which row 11 forbids.
Fix: each branch's owner replaces the path with a relative one and pushes. That leaves it in the history; removing it there needs a history rewrite and a force push, which is the owner's call. The repository owner's account name is public anyway, so the added exposure is small.

**C2. `lead: STATUS.md` and `results/followup/s11_third_sector.md` say more about A9 than the data allow** (rows 3, 13). "Linked candidate in three TESS epochs" / "TESS saw the object a third time". One code gets S/N 5.1; the other, on the same pixels, gets 4.3 and says not found (see round 1).
Replacement: "A third-epoch candidate in 2026: S/N 5.1 in one code, not reproduced by a second (4.3). The same pixels, so neither is an independent sighting."
The fading of "about 1 mag more than a solid body" rests only on that 5.1, and the second reviewer's 2019/2021 brightness ratio disagrees with it at about 2 sigma. `FINDINGS.md` A9 already says the two disagree and is right as it stands.

**C3. `FINDINGS.md` is behind `lead: results/OBJECTS.md` (16:55 UTC snapshot)** (row 13). OBJECTS now lists 26 unidentified objects (A1 to A26), 6 "confirmed from the ground" including A26 (about 163 au orbit, one session, not reviewed). FINDINGS stops at A13 and says of N1 (now A14) "no review, no single image from the ground"; A14 is now "confirmed by stacked images only". Not wrong for its stated date, but no longer the latest. Suggested line at the top: "Newer, not yet on this page: A14 to A26 in `results/OBJECTS.md` on branch `lead`; none of them has been through the search for earlier discoveries described below."

## Round 1, 17:21 UTC

Looked at: all branch heads at about 17:14 to 17:20; CHECKS.md, BRIEF.md, FINDINGS.md, README.md; `assistant/uncertainty/`, `assistant/papers-check/`; lead STATUS, PROTOCOL, FOLLOWUP, OBJECTS; checker CORRECTIONS (rounds 4 to 19); fable-s11 review.

### A9: the disagreement between `lead` and `fable-s11` (first task)
Compared from code and saved outputs by an Opus subagent; I checked the joint-flux line and the flux scale myself. No pixels are in git, so nothing was re-run.

| | lead | fable-s11 |
|---|---|---|
| Orbits | 15 TESS places and the DECam source of 23 May 2018; 6,000 samples, place good to 0.6 px | TESS S11 and S37 only; 401 orbits, 99% range about +-22 to 27 px, free shift of +-1.5 px per sector |
| Cleaning | survey cleaner (splines, principal components) | running median, smoothing, mask |
| Needed to pass | about S/N 3.1 (p 0.01) | z 5, about S/N 5.1 against its own shifted copies |
| Result | 5.1 (flux about 0.157 +- 0.031 e/s) | 4.3 at its own best place (about 0.14 +- 0.03 e/s) |

- The lead's place is **inside** fable-s11's search area, about 16 px from its best orbit. In Sector 101 fable-s11's best single peak is 0.8 px from the lead's place (2.9 there, 4.3 for the lead).
- Each could see about the same flux: both reach S/N about 30 per e/s. At 0.157 e/s fable-s11 would expect about 4.7 to 5.0 and its planted-source test found 4 of 10 at 0.15. So the two results are compatible, and neither "seen" nor "not there" is earned.
- A small fault in `fable-s11: review-s11/joint4.py` line 39: the "common flux 0.08 e/s" is divided by the noise spread; as measured it is about 0.115. S/N is not affected.
- Not checked: how much of a source each cleaner keeps in S100/S101.
- Cheap test: run only the lead's main orbit set, no free shifts, 1,000 shifted copies, pass line written first, on fable-s11's cleaned cubes. It tests the code, not the sky.

### Row 7: the position error fixed at 09:06 UTC
Traced by an Opus subagent; I checked that all 23 branches holding `search/load.py` contain the fix commit 71595ea.
- **No position still in use was found to carry the error.** Field files store pixels; the linker and known-object desk recompute the sky with the fixed code; the pipeline's own known-object match was never affected.
- `survey-e: results/tool-e/s19-1-2_blind_forward.json` (08:39) has the faulty positions (median 19 arcsec) and no warning in the file. Nothing uses it.
- `methods: METHODS.md` test 2 ("refine 100 peaks") and later runs on that cube use sources planted before the fix. Not on `lead` or `main`. A note there is enough.
- `survey-n: tools/n/gridsize.py:12` still has the old line (grid size only).
- Not checked: orbit files and pickles numerically; a separate 13 arcsec miss at one place (S19 1-2) is still unexplained (check 3, trail.md break 1).

### Row 3: uncertainty
- A9's flux above; "V 23.1 +- 0.25" is the S/N error only, of the best of many orbits.
- The first pass (trail.md) has not been sampled yet: a subagent is doing it for round 2.

### Row 4: papers
- Not yet sampled; a subagent is doing it for round 2. lead reports LITERATURE.md corrected at 17:08; not verified.

### Row 5: found by somebody else?
- Zenodo 25370843 (L. Skarada, 18 December; six trans-Neptunian objects sent to the MPC, "LSDD002" to "LSDD007") had been listed by the project "as a record only". I opened its six position files and orbit summaries: **none matches A1 to A13 or the newer ones by tilt and node**, and their places are elsewhere. Credit for those objects is theirs.
- JPL's small-body database (query today, perihelion beyond 5.5 au): nothing like A26. 2014 RK86 has elements close to A18 (tilt 26.4, closest 22.0 au) but is at 35 au and 3 degrees away in August 2020 against A18's 24 au: **not A18**.
- New on Zenodo on 22 and 23 December (Sharma 25508279 v1.1; Garcia 25567714; Pal 25554829): the first two were already listed by the project; Pal's is a prediction paper, not opened.
- Web search for new TESS or circular news: nothing on any of our objects. These were thin searches.
- **Gap:** the known-object desk's reverse test (`tools/k/reverse.py`) holds A1 to A10 only, and the three search sessions covered A1 to A13. A14 to A26 have had element checks by their own sessions only.
- Not checked: minor planet circulars one by one, SkyDex commits since 12:38, embargoed lists.

### Row 6: the MIT group (Han et al. 2026)
- MIT's Candidate-5 is OBJECTS B24 ("very probably"), not A23, which also lies on S2 1-1 and S29 1-1 (checked: different place, 31 au against 37).
- No new comparison of A14 to A26 with the paper was made by me this round.

### Row 11: public, nothing personal
- Scanned all branch tips: e-mail addresses, Windows and home paths, key patterns, commit authors, file sizes. **Found C1 above.** No e-mail address of a person, no key; commit authors are "noreply".
- `archive-files` holds image cutouts of 5 to 6 MB; CLAUDE.md asks for results under 1 MB. Public survey images, nothing personal seen in names; headers not read.
- Not checked: quotation length; inside binary files; old commits beyond a search for paths and addresses.

### Row 13: what is told against the latest results
- C2 and C3 above. README's definition of "confirmed from the ground" now carries the checker's caveat.
- A new branch `safeguards`, a checker "final check" and first report drafts appeared at 17:15 to 17:21; not yet read.
