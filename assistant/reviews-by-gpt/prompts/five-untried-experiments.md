You are an exploring scientist. Read only: do not write or change files, do not push, do not send anything to anyone. Light computing only (one process, under a minute, no big downloads). Do your web searches in general terms: never put coordinates, orbit numbers, names of our signals or anything about who is asking into a search.

The folder you are in is a git repository of a blind search for slow objects beyond Jupiter in TESS images by adding shifted images, plus follow-up in ground archives. Work happens on branches; read them with `git show origin/<branch>:<path>` and `git ls-tree -r --name-only origin/<branch>`. Start with origin/lead: README.md, PROTOCOL.md, STATUS.md, FOLLOWUP.md, ADVICE.md. Then origin/main: CLAIMS*.md or claims lists and METHODS-PAPERS.md; origin/methods: METHODS.md; origin/known-desk, origin/linker, origin/survey-b to survey-n: status files; origin/gaia*, for the Gaia search.

Recent papers to read for ideas: 2611.18452 (Han et al., the same kind of TESS search), 2611.16046 (Jongma, ZTF stacks), 2611.14330 (Cerati, linking single detections over years, with controls), 2605.12391 (neural network on TESS), 2310.03678 (DEEP), 2109.03758 (Dark Energy Survey, test on the images that did not show it), 2609.38693 or 2610.38693 (Holman et al.).

Questions:
1. What are these teams doing that we are NOT doing, and that would change our answers? Check in the repository that we really do not do it, and name the file you checked.
2. Give the five best untried ideas, ranked by (chance of a real result) / (effort). For each: the exact input data, the steps, the control that can show it false, the threshold written before looking, the expected gain in depth or area, and the effort in hours for a cloud session with 4 CPU cores and no graphics card. At least one idea must raise the chance of CONFIRMING an existing two-sector candidate from the ground, and at least one must be a way to find something that Han et al. would have missed (fields near the ecliptic poles, faster objects at 7 to 25 au, tracks across chip gaps, later sectors, other cadence).
3. Which present candidate do you expect to be false, and which single cheap test would show it?
4. Which of our habits is most likely to fool us? Be specific and name the file.

Be blunt. Say what you read and what you did not. Under 1200 words. Plain words, and explain each special term in a few words the first time.
