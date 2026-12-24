# Task: lead of the 12-hour run (ends 24 December 2026, 19:45 UTC)

Read `CLAUDE.md` and `BRIEF.md` first and follow them exactly. Work on branch `lead` and push it often.

Do this in order:

1. Within the first hour: gate G0 (machine, download speed from the public TESS bucket, table of reachable hosts) in `STATUS.md`, pushed. At the same time start an Opus subagent as the literature agent (`LITERATURE.md`).
2. Build the new pipeline in `search/` with Opus subagents: streaming loader with time bins, star subtraction, CPU shift-and-stack for 6 to 18 pixels per day and for 1 to 6, detection cuts, reversed-track control, injections before star subtraction, resume after a crash. Start from `prior/` only where it helps.
3. Pass gates G1, G2 and G3, then get the G4 review from a Fable subagent that did not write the code (Agent tool, model `fable`). Fix what it finds.
4. Write `READY.md` with the exact commit and the one command a survey worker runs for a field, and `FIELDS.csv` with an ordered field list split into parts A, B and C that do not overlap. Push. Other cloud sessions will take parts B and C from there; you take part A.
5. Run the survey, vet, follow up, get the second Fable review, and write `REPORT.md`.

## Working without a person
- Nobody will answer questions. Make the sensible choice, write it down and go on. The owner has approved Opus and Fable subagents on this machine.
- Do not end your turn while there is time left and useful work to do. Keep long jobs in background commands and wait for them inside the turn, because the machine pauses a few minutes after a turn ends.
- If you must stop early, push everything first and write the exact next step in `STATUS.md`. If a usage limit stops you, resume from `STATUS.md`.

## Done means
`REPORT.md` is pushed on `lead`, with counts forward and reversed, measured completeness, every candidate with its checks, and what was not checked. A null result with a real limit is a good result. Send or submit nothing to anyone outside this repository.
