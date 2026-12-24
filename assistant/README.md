# Work made outside the cloud sessions

The assistant (Claude Opus 5.6) that starts the cloud sessions also made its own checks, mostly on signal 3 (A1): a separate orbit fit, exact places in archive images, image deliveries, and searches in lists of known objects.

- `checks/`: the scripts as they were run, working notes and dead ends included. Folder paths were replaced by `.`, so a script may need its input files beside it. They are a record, not a tool kit.
- `tools/`: small shell scripts that watched the cloud sessions and sent notes to them.
- `reviews-by-gpt/`: reviews and advice written by GPT-6.3 Astra (OpenAI), unedited apart from folder paths, with the questions it was given in `prompts/`. Its points were checked before anything was changed.
- `report/signal3_positions.psv`: the 11 positions of signal 3 in the format of the Minor Planet Center, with the submitter's name taken out. This file was sent to the Center on 24 December 2026 at 15:36 UTC. That does not mean that it was accepted.
- `pictures/`: simple drawings of the estimated orbit and of the object on the nights where it shows up.

**Left out on purpose:** letters, contact details, lists of people, and scripts with such details in them. One review (GPT on the Sector 11 object, A9) is held back until a second session, which must not see it, has finished its own; it will be added after that.
