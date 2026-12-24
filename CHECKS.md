# Standing checks (from 24 December 2026, 17:15 UTC, until the final reports are checked, 21:00 UTC)

The owner asked for each of these in person, and on 24 December: "Make sure all of the checks I have told you about in this session are continuously worked on". The owner is not an astronomer and cannot see what goes wrong, so a check that stops is a fault. Each one is repeated; none is ever "done" while results still change.

| # | The check, close to the owner's words | One round does this | Who | Where the result stands |
|---|---|---|---|---|
| 1 | Correct the words, and name the technical terms we should think about | New or changed text: words that sound surer than the evidence, terms not explained, ideas an astronomer would raise at once | session `checker` | `CORRECTIONS.md`, `GLOSSARY.md` on `checker`; first list `assistant/uncertainty/terms-to-think-about.md` |
| 2 | Keep reading about this field online and correct what is said | New statements against the primary source | `checker` | `CORRECTIONS.md`, `ALERT.md` |
| 3 | Uncertainty accounted for across data and transforms | Every new or changed number: is its error measured, assumed or missing; is it carried through the next step; frame, date, unit and filter named; tries counted | session `checks`; measurements by GPT-6.3 Astra (`tasks/astra/errors.md`) | `CHECKS-LOG.md` on `checks`; first pass `assistant/uncertainty/trail.md` |
| 4 | Research papers properly understood and applied | Every new citation opened and compared; every method in the code compared with its paper, its conditions and its limits | `checks`; first passes by two readers; repairs by sessions `safeguards` and `refloor` (`tasks/repairs.md`) | `CHECKS-LOG.md`; `assistant/papers-check/`; `SAFEGUARDS.md`; `REFLOOR.md` |
| 5 | Has somebody already found these objects? | The latest orbit of every object against lists that changed since the last round (Minor Planet Center, JPL, SkyDex, OrbitSift, Zenodo, arXiv, circulars) | `known-desk` (positions), `checks` (news and new lists) | `KNOWN.csv` on `known-desk`; `CHECKS-LOG.md`; `assistant/earlier-discoveries/` |
| 6 | Do our signals match the finds of the MIT group? | New signals and links against Han et al. 2026, elements in the same frame and for the same date | `known-desk`, `checks` | the same |
| 7 | Did the position error get fixed? | The column error of `search/load.py` (up to 107 arcsec, fixed 24 December, 09:06 UTC): does any number still in use come from code or files before the fix, on any branch? The error of the sky map that remains: see check 3 | `checks` | `CHECKS-LOG.md` |
| 8 | Are there better techniques? Ask Fable and Astra | Ideas not tried, tested on known answers | `methods`, `wider`, Astra | `METHODS.md`, `WIDER.md`, `assistant/reviews-by-gpt/` |
| 9 | Faster, more accurate, more expansive | See `tasks/efficiency.md` | `speed`, `wider` | `SPEED.md`, `WIDER.md` |
| 10 | Results reviewed by another model | Every claim of "passed our ground test" measured again by a session that did not make it | `fable-review`, `fable-followup-2`, Astra | `REVIEW-FABLE.md`, `assistant/reviews-by-gpt/` |
| 11 | All work public, nothing personal in it | Scan of all branches for personal details, local paths, keys, long quotations; is every result, tool and failure in the repository? | `checks`; the owner's assistant before every push | `CHECKS-LOG.md` |
| 12 | Answers of the Minor Planet Center | Mailbox and public pages | the owner's assistant | told to the owner |
| 13 | What the owner and others are told matches the latest result | `FINDINGS.md`, `README.md` and the letter against the branches; two sessions that disagree must both be named | `checks`, the owner's assistant | `CHECKS-LOG.md` |

## How session `checks` works (Sonnet, branch `checks`)
- A round every 25 minutes until 21:00 UTC. `git fetch`, then only what changed since the last round, the most important first. In each round every check that is yours (3, 4, 5, 6, 7, 11, 13) gets a line in `CHECKS-LOG.md`, also when nothing was found: time, what was looked at, what was found, what was not looked at.
- Findings that change a public sentence go to the top of the log under "To correct now": the sentence, why it is wrong, the evidence (branch, file, line, or paper and section), a replacement. The owner's assistant reads this part.
- `ALERT.md` on your branch only when something the owner was told is wrong in a way that matters, or somebody has published what we claim. The assistant is woken by it.
- Do not trust the first passes listed above: they were made by one reader each and nobody has repeated them. Take a sample of what they call "right" in every round.
- A disagreement between two sessions is a finding, not something to smooth over. The first one is waiting: `lead` says that A9 was seen in Sectors 100 and 101 added together (S/N 5.1, `results/followup/s11_third_sector.md`), `fable-s11` says it was not found in its own joint test (`REVIEW-S11-FABLE.md`, step 4). Which orbits, which cleaning, which flux could each have seen? Do not decide by majority.
- Use an Opus subagent for code and orbit arithmetic and for checking a method against its paper. No heavy computing.
- When `REPORT.md` and the other final reports appear, check them first, all checks, line by line, and write `FINAL-CHECKS.md`.
