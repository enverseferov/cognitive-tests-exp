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
uv run live-cognitive --label before --record    # measurement BEFORE exercise
uv run live-cognitive --label after --record     # measurement AFTER exercise
```

Output:
- `data/muse_<date_time>.txt` — raw recording
- `data/cognitive_<label>_<date_time>.csv` — one value per second
- `figures/cognitive_<label>_<date_time>.png` — plot

---

## 2. Cognitive test battery

```bash
uv run cognitive-battery                         # all 6 tests
uv run cognitive-battery --only Stroop           # Stroop only
uv run cognitive-battery --only Stroop Flanker   # several tests
uv run merge-battery                             # rebuild the team results file
```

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
- **SPACE** — start, **R** — re-enter the participant

The chosen order is saved to `data/test_order.json` and is used for the next sessions too, until it is shuffled again or reset.

**ESC** — stop early (the data is saved)

Output:
- `data/P<number>_<group>_<date_time>.xlsx` — participant results (saved after every trial)
- `data/P<number>_<group>_<date_time>_timing.csv` — test order, position and start/end time of each test
- `data/cognitive_tests_team_results.xlsx` — all participants together

The team file is rebuilt from all participant files at the end of every session. Do not edit it by hand: changes are lost at the next rebuild. If it was overwritten (e.g. saved from Excel) or deleted, run `uv run merge-battery`.

