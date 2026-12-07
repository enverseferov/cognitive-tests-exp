# Run commands

All commands are run from the project folder:

```bash
cd ~/projects/cognitive-test-exp
```

---

## 0. Headset battery

```bash
uv run muse-battery
```

Shows the Muse battery level in percent (answer in 5–20 s). Safe to run during a recording: it will not be interrupted.

---

## 1. Live cognitive load plot

```bash
uv run live-cognitive --label control --participant 6 --record      # control session
uv run live-cognitive --label experiment --participant 6 --record   # experiment session
```

`--label` (`control` / `experiment`) and `--participant` are required: they go into the file names.

Output:
- `data/muse_<date_time>.txt` — raw recording
- `data/cognitive_<label>_eeg_<date>_<time>_P<number>.csv` — one value per second
- `figures/cognitive_<label>_eeg_<date>_<time>_P<number>.png` — plot

---

## 2. Cognitive test battery

```bash
uv run cognitive-battery --label control                 # all 6 tests, control group
uv run cognitive-battery --label experiment              # all 6 tests, experiment group
uv run cognitive-battery --label control --order 312654  # set the test order by hand
uv run cognitive-battery --only Stroop                   # Stroop only (group is asked on screen)
uv run cognitive-battery --only Stroop Flanker           # several tests
uv run merge-battery                                     # rebuild the team results file
```

Without `--label` the group is asked on screen.

Tests default order:

1. Digit span (memory)
2. Corsi / sequence tiles (memory)
3. Go/No-Go (inhibitory control)
4. Stroop (inhibitory control)
5. Flanker (inhibitory control)
6. Maze

On the confirmation screen (after entering the participant number and group):
- **S** — shuffle the test order
- **D** — back to the default order
- **O** — type the order by hand as test numbers from the list above, e.g. `312654` = Go-NoGo, Digit span, Corsi, Maze, Flanker, Stroop
- **SPACE** — start, **R** — re-enter the participant

The chosen order is saved to `data/test_order.json` and is used for the next sessions too, until it is changed again.

**Same order on several computers:** each computer keeps its own `test_order.json`. Shuffle on one computer (**S**), then type the same numbers on the others — with **O** on the confirmation screen or once with `--order 312654`. `--order` also accepts `3,1,2,6,5,4` or test names: `--order "Go-NoGo, Digit span, Corsi, Maze, Flanker, Stroop"`.

**ESC** — stop early (the data is saved)

Output:
- `data/cognitive_<group>_battery_<date>_<time>_P<number>.xlsx` — participant results (saved after every trial)
- `data/cognitive_<group>_battery_<date>_<time>_P<number>_timing.csv` — test order, position and start/end time of each test

Files with the old names (`P<number>_<group>_<date_time>.xlsx`) are still included when the team file is rebuilt.
- `data/cognitive_tests_team_results.xlsx` — all participants together

The team file is rebuilt from all participant files at the end of every session. Do not edit it by hand: changes are lost at the next rebuild. If it was overwritten (e.g. saved from Excel) or deleted, run `uv run merge-battery`.

