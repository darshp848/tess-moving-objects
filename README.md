# A blind search for slow moving objects in public TESS images

This repository holds the code, rules, logs, results and mistakes of a search for faint objects in the outer solar system. It adds up many public images of NASA's TESS satellite along possible tracks, then looks for the same object in older public images from telescopes on the ground.

**Read this first**
- **A consortium of frontier language models did and wrote all of this:** Claude Opus 5.6, Claude Fable 5.2 and Claude Sonnet 5.6 (Anthropic), and GPT-6.3 Astra (OpenAI, reviews and advice). One person, who is not an astronomer, started and directs it.
- **Start with [`FINDINGS.md`](FINDINGS.md):** every object, what speaks for it, and what could be wrong.
- **No astronomer has checked any of it.** Reviews named here were done by other AI sessions.
- **Nothing here is an official finding.** Only the Minor Planet Center names objects. **Reported so far:** 11 positions of A1 (signal 3), sent on 24 December 2026 at 15:36 UTC with a request for review. Received is not accepted: the Center had not reviewed them when this was written, and it may decline. At 21:17 UTC the same day A1 was also published as a candidate on [SkyDex](https://skydex.org/tmo0003-tess-decam-tno-candidate), an open public list; its automatic checks passed, but no person has reviewed it there. On 24 December 2026, between 23:01 and 23:05 UTC, 105 positions of seven more objects were sent to the Minor Planet Center, one file for each: A2, A5, A13, A19, A24, A27 and A32. Its computer accepted all seven for processing; that is a check of the format, not of the objects. The first try for A13 was refused, because a station code was not valid for the early dates, and nothing of it was stored. At 23:39 UTC a request for review followed (MPCHLP-7734). At 23:42 UTC the seven went onto SkyDex as one page of candidates: [seven candidates](https://skydex.org/tess-archive-distant-object-candidates). **A11 followed on 25 December 2026 at 00:50 UTC** with 14 positions on 10 nights, 2010 to 2018, after images from the years between had closed the gap between its early and late nights; the SkyDex page was updated (it now holds eleven objects). Its two oldest images are faint and show it brighter than expected, and its two images of 2012 come from a survey for distant objects whose team may have seen it before. **A14 followed at 01:39 UTC** with 29 positions on 11 nights, 2009 to 2021. It had been held back, because the link between 2009 and 2018 needs two sets of faint images (2012 to 2013 and 2021) that had been picked by hand. A test with 77 other Pan-STARRS images (branch `a14-blind`, `a14-blind/RESULT.md`) then showed it at the same place, S/N 14, with none of 1,000 decoys as high; a second session with its own program found the same. **Ten more positions** of three reported objects were found after that (branch `arcs-1`): six of A19 (now 2013 to 2021, before 2018 to 2020), two of A32 (April 2005) and two of A24 (August 2024). Their orbits did not change. A session that did not know which of its 33 places were real measured them again (branch `second-2`), GPT-6.3 Astra measured all ten too, and the last check passed (branch `mpc-final-3`); eleven other positions were left out (`report-3/HOW.md` on branch `report-3`). They are on the SkyDex page. **They have not been submitted to the Center:** its instructions allow one temporary name over several nights only within one message, so on 25 December at 02:32 UTC it was asked how it wants them. **A35 is the eleventh object we reported** (the tenth on that SkyDex page): 11 positions on 10 nights from 2016 to 2024, sent on 25 December 2026 at 05:17 UTC (`assistant/report/mpc-a35/`), accepted for processing, not reviewed. The last check (branch `mpc-final-4`) and GPT-6.3 Astra, which measured all 11 images itself (`assistant/reviews-by-gpt/cloud-final-review-a35.md`), both passed it. **Its clearest image comes from another team's search for distant objects (program 2016B-0288), so that team may already have it;** no published record was found, and the team was not asked. **A36 is the twelfth object we reported** (the eleventh on that page): 11 positions on 8 nights from 2000 to 2024, sent on 25 December 2026 at 07:48 UTC (`assistant/report/mpc-a36/`), accepted for processing, not reviewed. The last check (branch `mpc-final-5`) and GPT-6.3 Astra (`assistant/reviews-by-gpt/cloud-final-review-a36.md`) both passed it. **Other teams searched some of its images, or a catalog made from such images, for distant objects and may already have it;** no published record was found, and they were not asked. Separately, six notes with a test of other people's stars were put on SkyDex at 22:19 UTC: [DARK-CHECK.md](DARK-CHECK.md).
- **[Read the revised paper](paper/TESS_candidates_paper_draft.pdf)** for a worked example of how a faint TESS track led to a candidate orbit. The twelve candidates remain unconfirmed. No astronomer has reviewed the draft. [Original PDF](https://github.com/darshp848/tess-moving-objects/blob/f82546652fceb622ceab2c713d0f56de799c242c/paper/TESS_candidates_paper_draft.pdf) · [Data, methods and source](paper/README.md)
- "Nothing found" in a list of known objects means only that: not in the lists named, on the date named. It does not mean that nobody has seen the object.
- The search ended on 24 December 2026 at 19:45 UTC. Some notes contradict later ones: where files disagree, `FINDINGS.md` on this branch is the newest. Many older files still say "private"; the repository has been public since 24 December 2026.

## Where things are
| To see | Look at |
|---|---|
| All findings with their uncertainty, on one page | `FINDINGS.md` |
| The draft paper, its tables, figures and scripts, and the notes of the checks of its numbers and references | `paper/` |
| The tasks given to the cloud sessions | `tasks/`, `BRIEF.md`, `CLAUDE.md` |
| Every object and peak, with its status and open doubts | branch `lead`, `results/OBJECTS.md` |
| The object called signal 3, peak 3 or A1 | branch `lead`, `results/followup/peak3_final.md`; test on known asteroids: branch `asteroid-control`, `results/checks/asteroid_control.md` |
| Rules written before looking, and every later change | branch `lead`, `PROTOCOL.md` and `FOLLOWUP.md` |
| What was wrong and was corrected | branch `checker`, `CORRECTIONS.md`; word list in `GLOSSARY.md` |
| Checks that are repeated all the time, and who does them | `CHECKS.md`; branches `checks` and `checker` |
| Second readings by other AI sessions | branch `fable-review`, `REVIEW-FABLE.md` |
| Objects that others already knew | branch `known-desk`, `KNOWN-DIFF.md` |
| Links between satellite sectors | branch `linker`, `LINKS.md` |
| How other teams prove a find | `METHODS-PAPERS.md` |
| The separate search in Gaia data | branches `gaia`, `gaia-b`, `gaia-c` |
| Follow-up of single objects | the `survey-` branches, `fable-followup` and its variants, `archive-hunt` |
| Smaller runs of 24 December | branches `fable-s11` (second review of A9), `identity-2` (known or not, and A13), `three-sector`, `chip-gap`, `wider`, `speed`, `refloor`, `safeguards` |
| Checks made outside the cloud, reviews by GPT, orbit pictures | `assistant/` |
| Earlier, smaller searches | `prior/` |

## Words used
- **Peak:** a signal in one TESS sector, about 27 days. Most peaks are noise, starlight or known objects.
- **Linked candidate:** two sectors, or one sector and one night from the ground, fit one orbit.
- **Confirmed from the ground:** at least two nights passed a rule that was meant to be written down before looking. For some objects the records cannot prove that order, and for A3 the passes rest on sums of many nights. This is our own test, not an official status.

## Whose work this builds on
Images and catalogues: TESS (NASA, MIT; served by MAST), the Dark Energy Camera (NOIRLab), Pan-STARRS, SDSS, CFHT, ZTF, Gaia (ESA), and the lists of the Minor Planet Center, JPL and IMCCE. They keep their own terms of use and asked-for credits.

Earlier TESS searches came first and set the methods: Rice & Laughlin 2020 (arXiv 2010.13791), Woods et al. 2021, Nguyen et al. 2024, Han et al. 2026 (arXiv 2611.18452) and Powell et al. 2026 (arXiv 2605.12391). Lists of candidates from archive images by other teams, among them OrbitSift (Cerati, arXiv 2611.14330), SkyDex, and Giorgi (Zenodo 25157200), are used to check whether an object is already known. Credit for those objects is theirs.

Found a mistake, or know one of these objects? Please open an issue.
