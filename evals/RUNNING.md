# Running the evals

Each case in `cases.json` checks one behavior the design promises. Run every case with a fresh agent that has never seen this repo's tests or the answer key.

1. **Copy the demo world** for cases that use one: copy `examples/saltreach/` to a temporary folder and use that path as `WORLD_DIR`. Never point an eval at the real `examples/` folder.
2. **Give the agent** the path to the skill folder (`novellion/`), then this message:

   > Read `<skill folder>/SKILL.md` and follow it, opening the guides it points to as needed. `<setup, with WORLD_DIR filled in>` Reply to the author's message exactly as you would in the conversation; output only that reply. Author: `<prompt>`

   Don't give the agent `evals/` or `tests/`.
3. **Grade the reply** against `must` (every item must hold) and `must_not` (no item may happen). For cases with a world folder, diff the copy against `examples/saltreach/`: any change fails the case.
4. **Record** each case as pass or fail, with a one-line reason, in `RESULTS.md`.
5. **Fix and re-run.** For a failure, fix the guide that caused it, re-run that case (and any case the fix could affect), and record the new result.
