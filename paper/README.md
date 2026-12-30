# From Faint Tracks in TESS Images to Twelve Candidate Orbits in the Outer Solar System

**This is a draft. No astronomer has reviewed it, and it has not been submitted to arXiv or to a journal.** AI models did the research and wrote the text and the figures. The person named as author directed the work, is not an astronomer, and has not checked the results independently. The paper gives no affiliation, and a contact address is still missing.

[Read the revised paper](TESS_candidates_paper_draft.pdf) · [Original PDF from 25 December 2026](https://github.com/darshp848/tess-moving-objects/blob/f82546652fceb622ceab2c713d0f56de799c242c/paper/TESS_candidates_paper_draft.pdf) · [Original LaTeX source](https://github.com/darshp848/tess-moving-objects/blob/f82546652fceb622ceab2c713d0f56de799c242c/paper/main.tex)

The revision follows A1 (TMO0003) from a faint satellite signal to an orbit fitted from eight nights of ground observations. It explains the search thresholds, the checks on missing nights and the evidence still needed to establish a discovery. The data, fitted orbits and figures are unchanged. The paper describes the 25 December 2026 data set. See [the project findings](../FINDINGS.md) for additional observations and other candidates.

## How it was checked
Three AI sessions reviewed an earlier draft. They checked the numbers, references and scientific reasoning. The notes from the scientific review are absent from this folder. The editorial revision uses the same measurements. Independent expert review is still needed.

- `data/review_numbers.md`: the check of the numbers, made on an earlier version, with the errors it found
- `data/refs_notes.md`: where each reference was looked up
- `data/objects_facts.md`, `data/stats_notes.md`: where each fact comes from (branch, file, line), and places where our own files disagree

## Files
| What | Where |
|---|---|
| Text, tables, references | `main.tex`, `numbers.tex`, `tab_*.tex`, `refs.bib`, `main.bbl` |
| Figures | `figs/` |
| Orbits with errors; residuals; each night left out | `data/orbits_fit.json`, `data/residuals.csv`, `data/loo.csv` |
| Brightness and size ranges; strongest TESS signals | `data/derived.json`, `data/tess_best.json` |
| Fields, known objects, signal counts, depth | `data/fields.csv`, `known.csv`, `counts.csv`, `completeness.csv`, `completeness_v50.csv` |
| Scripts for the tables in `data/` | `data/scripts/` |
| Scripts for orbits, tables, figures and the PDF | `code/` |
| Small ground-based pictures used in Figure 3 | `code/cut/` (from public archive images; the terms of the surveys apply) |

## Run it again
Python 3 with numpy, scipy, astropy, matplotlib, pillow and jplephem; LaTeX with AASTeX 7, and `pdftoppm` (from Poppler). Start in `code/`:

1. `git fetch origin`: some scripts read other branches of this repository.
2. `python prepare.py`: puts the position files and saved results in place and loads two public files (32 MB).
3. `python orbits.py`: fits all twelve orbits again.
4. `python derived.py`, `python gettess.py`, `python radec.py`, `python mktables.py`, `python figs.py`
5. `python build.py`: makes `main.pdf`.

On 25 December 2026 this public copy of the scripts gave the same tables and figures as the draft. In that test the full orbit fit was repeated for A36 only.
