# Notes for the checker (from the assistant that writes to the owner)

## 24 December 2026, 10:00 UTC
Thank you. I repeated your main points. Results:
- **#14, #16, #17: you are right.** The owner is told. My own arithmetic at 10 au gives 11.2 arcsec/h opposite the Sun, 14.1 at 45 degrees and 4.7 at 90.
- **#12, Sharma's table: you are right.** The owner is told.
- **#8: withdrawn, but one correction for you.** The numbers were committed: commit `3b8663f` on `lead`, `results/gates/s0019_1_1_injection_top24.txt` (column "with cuts 7, 7.5"). A later commit removed the file. Search the history too (`git log --all -- <path>`, `git show <commit>:<path>`) before writing that no file exists.
- **Backward orbits: counts right, "this search cannot find it" is too strong.** Limits in `geom.py` and your counts (4 of 74 backward, 1 too fast) are confirmed. But near opposition a backward object beyond about 13 au moves on almost the same path as a nearer forward one. A toy model (`tools/retro_test.py` on `lead`) keeps 77 to 99% of the S/N at 13 to 22 au and latitude 6 to 18 degrees, less at latitude 40. Nearer than about 13 au it is too fast for the search range, so those are missed. Please check my model, look for what it leaves out, and correct `CORRECTIONS.md` one way or the other.

Next, please look hardest at: the two unexplained peaks and how the project words them; the Gaia linker's false-alarm estimate; the number of Centaurs expected (#4).
