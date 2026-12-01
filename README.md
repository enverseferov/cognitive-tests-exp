# Cognitive Experiment

## How the cognitive battery saves results

### Files in the `data/` folder

| File | Contents | When it is written |
|---|---|---|
| `P<number>_<group>_<date_time>.xlsx` | All results of one participant | After every trial |
| `P<number>_<group>_<date_time>_timing.csv` | Test order, plus start and end time of each test | After every test |
| `cognitive_tests_team_results.xlsx` | All participants together | Rebuilt at the end of every session |
| `test_order.json` | The last chosen test order | When the order is shuffled (S) or reset (D) |

### What happens during a session

1. The researcher enters the participant number and group and presses SPACE. A new participant file is created.
2. After **every trial**, the participant file is saved again with all the data so far. If the program crashes or is closed, everything completed up to that moment is kept.
3. After **every test**, a row is added to the timing CSV.
4. At the **end of the session** (or after ESC):
   - the participant file is saved one last time;
   - the team results file is **rebuilt from scratch** from all participant files in `data/`.

### The participant file is the source of truth

- The file name contains the date and time down to the second, so two participants never share a file. If a participant number is entered twice by mistake, the program shows a warning and creates a second, separate file. The first file is not touched.
- The **Summary** sheet has one row: test order, order mode (default or shuffled), whether all tests were finished, and the main scores of every test.
- Every test has its own sheet with one row per trial. Practice trials are not saved.

### The timing CSV

The timing CSV is used to line up the tests with the EEG recording. Each row contains:
- participant and group;
- order mode and the full test order;
- position of the test in the order and the test name;
- start time, end time and duration;
- `completed` (1 = finished, 0 = stopped with ESC).

### The team results file

The team file is **never appended to**. It is built again each time from all participant files, oldest session first. As a result:

- **It cannot lose participants.** If it is overwritten (for example, saved from Excel with an old copy) or deleted, the next session or the command `uv run merge-battery` restores everyone.
- **Do not edit it by hand.** Manual changes are lost at the next rebuild.
- If one participant file is damaged, it is skipped with a warning, and all other participants are still included.
- If the file is open in Excel on Windows, the rebuilt version is saved under a new name. Close the file and run `uv run merge-battery`.

### Several participants in a row on one computer

When participants are tested one after another on the same computer, **no data is lost or overwritten**. Each participant gets their own file, and the team file is always rebuilt from all of them.

Things to keep in mind:
1. **Do not delete or move the `P*.xlsx` files.** They are the only source of the data. A participant whose file is removed also disappears from the team file at the next rebuild.
2. **The test order is shared between sessions.** If the order is shuffled (S) before one participant, the next participants get the same order until it is reset (D). The order used for each participant is always recorded in their files.
3. **Back up the `data/` folder regularly.** It is not stored in git.

### If something stops early (ESC)

- All data collected so far is saved.
- The interrupted test appears in the timing CSV with `completed = 0`.
- The Summary row shows "Finished all tests: no".
- The team file is still rebuilt.
