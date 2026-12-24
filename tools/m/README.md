# tools/m

`run_part.py`: claims, runs and pushes the free fields of part B from the middle outwards. It calls the frozen pipeline (`python -m search.field`) in a separate worktree at the commit that `READY.md` names, and changes nothing in it. `order.json` is the order, written before any field was loaded. `notes.md` holds the hand-written part of `STATUS-M.md`.
