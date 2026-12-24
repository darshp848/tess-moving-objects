# Helper scripts of worker M

Copied here on 24 December 2026 because the owner asked for every script that a result depends on. They hold paths of my cloud machine (`/home/user/...`) and would need small edits elsewhere.

| File | Use |
|---|---|
| `vet.sh` | all light checks of one finished field: `near.py`, `cross.py`, `shortarc.py`, `boxes.py`, and one picture sheet |
| `cross.py` | asteroid trails along a track, after `crossing.py` of session S |
| `ahead1.py` | where one peak should be in other sectors; uses the code of session P (`tools/p` on branch `linker`) |
| `pairorb.py` | first try at one orbit through the S9 and S36 peaks; `tools/p/pair.py` of session P replaced it |
| `jpl_ident.py` | JPL small-body search around a place seen from the Earth's centre |
| `addnote.py` | adds hand notes to `notes.md` and `peak_notes.csv` and pushes |
| `wait.sh`, `news.sh`, `super.sh`, `chain.sh` | waiting, reading other branches, restarting the driver |

The orbit test of short-arc objects uses `ident.py` and `nb.py` of session F, on branch `fable-followup-2`; they are not copied here. Inputs and outputs are in `results/part-b/ident/`.
Run logs are in `results/part-b/logs/`, small check outputs in `results/part-b/checks/`. The picture sheets were joined from the PNG files in `results/part-b/`.
