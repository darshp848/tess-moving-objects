# Task: methods session (ends 24 December 2026, 19:45 UTC)

Your job is the owner's standing question: **is there a better technique than the one we are using?** You test, you report, the lead decides. Read `CLAUDE.md`, `BRIEF.md`, then `ADVICE.md` and `LITERATURE.md` on `origin/lead`. Work on branch `methods`, created from `origin/lead`. Never push to `main`, `lead` or a `survey-` branch.

## Rules for a fair test
- Change one thing at a time and compare it with the current method on the same cube, the same injections and the same random seed.
- Write down before each test what result would make you keep or drop the idea.
- Report recovery against magnitude and speed, reversed-track counts, and time. A gain in recovery with more false alarms is not a gain until both are at the same false-alarm rate.
- Use only gate fields and fields already named as test fields: Sector 19 camera 1 CCD 2 first, then one sparse CCD. Do not look at survey fields.
- Injections go in before star subtraction.

## Order of work
1. **Isolated Tracklet File matcher** (needs nothing from the lead). Source: `https://www.minorplanetcenter.net/iau/ITF/itf.txt.gz`, about 129 MB packed. Given a TESS track (time, position, rate, direction and their errors), find unlinked observations from the same weeks that fit. Test on real observations of a known Centaur during a TESS month, and measure the chance-match rate with reversed or shifted tracks. Drop it if there is less than one slow tracklet per field and month, or more than 0.1 chance matches per field.
2. **Number of peaks refined per tile:** 12 against 50, 100 and 200, with and without masking bright movers. Include tiles that hold a V 18.5 injection. Measure recovery at V 21 to 21.5.
3. **Rounding and grid step:** the loss at the grid stage with the present scheme, a single rounding, and a finer speed step, at equal running time.
4. **Negative-flux null** beside the reversed null: do the counts agree?
5. **Honest injections:** a wrong PRF width, orbits outside the search limits, a source that varies as it rotates.
6. **New ideas.** About every two hours, give a Fable subagent (Agent tool, model `fable`) your latest numbers and the current code and ask which technique to try next, including ones from other fields. Look the idea up before you build it. Test the best one. Write down the ideas you did not test, and why.

Start step 2 with the lead's code as it is now. If it does not run yet, finish step 1 first and fetch again.

## Reporting
Keep `METHODS.md` on branch `methods` current, with the newest result at the top. For each technique give one line: what changed, gain or loss with its error, false alarms, time, and one of "adopt", "drop" or "undecided". Then the details. Push after every test: the lead reads this file about once an hour. When something should be adopted, put the change in one small commit that applies cleanly to `origin/lead`, and name the commit in the table.

By 18:30 UTC push the final version, with what was not tested.

## Usage
Do not save tokens. Use Opus subagents for building and checking. The limits are the machine (4 cores: one heavy computation at a time) and the evidence rules.
