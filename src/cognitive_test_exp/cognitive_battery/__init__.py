"""
Cognitive Test Battery  (approx. 10 minutes)
=============================================
Six tasks, presented in a fixed order by default:
    1. Digit span (digit memory)              - memory (M)
    2. Corsi block-tapping (sequence tiles)   - memory (M)
    3. Go/No-Go                               - inhibitory control (IC)
    4. Stroop                                 - inhibitory control (IC)
    5. Flanker                                - inhibitory control (IC)
    6. Maze

Before the tasks start, the researcher types in the participant number and picks
the group (control / experiment), unless the group was given with --label.
On the confirmation screen the test order is shown:
    S = shuffle the order,  D = back to the default order,
    O = type the order by hand as test numbers (e.g. 312654), to use the same order
        as on another computer.
The order can also be given at start: --order 312654 (or 3,1,2,6,5,4, or test names).
The chosen order is saved to data/test_order.json and used for the next sessions too,
until it is changed again.

DATA
Results are saved as Excel workbooks in the "data" folder:
    data/cognitive_<group>_battery_<date>_<time>_P<number>.xlsx  -> this participant (saved after EVERY trial)
    data/cognitive_tests_team_results.xlsx   -> all participants together

The participant files are the only source of truth. The team file is REBUILT from all
participant files at the end of every session (it is never appended to), so it cannot
lose anybody: if it gets overwritten (e.g. saved from Excel) or deleted, just rebuild it:
    uv run merge-battery

Each workbook has these sheets:
    Summary     one row per participant with the main scores of every test
    Maze, Digit span, Stroop, Go-NoGo, Corsi, Flanker
                one row per trial, with descriptive column headers
Practice trials are not saved.

Install:     pip install pygame openpyxl
Run:         uv run cognitive-battery --label control   (from the project folder)
Fixed order: uv run cognitive-battery --label control --order 312654
Only some:   uv run cognitive-battery --only Stroop
Timing:      position, start/end clock time of each test and the test order
             -> data/cognitive_<group>_battery_<date>_<time>_P<number>_timing.csv
Stop early:  press ESC (the data collected so far is saved)

Do not edit the team file by hand - edits are lost at the next rebuild. If it is open in
Excel on Windows, the rebuild is saved under a new name instead (run merge-battery later).

PACKAGE LAYOUT
    config.py    settings (length / difficulty, file names, colours, default order)
    ui.py        Screen: window, text, key / mouse input, timing helpers
    tasks/       one class per test (base.py = shared CognitiveTest / SpanTest logic)
    results.py   everything written to disk: participant workbook, timing CSV,
                 team results file, saved test order
    app.py       Battery: participant setup, test order, running the tests; main()
"""

# also available as cognitive_test_exp.cognitive_battery:main (old entry point in pyproject.toml)
from .app import main, merge_main  # noqa: E402

__all__ = ["main", "merge_main"]
