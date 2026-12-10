"""Settings of the battery (change these to adjust the length / difficulty)."""

import os

FULLSCREEN = False             # set to True when testing real participants
WINDOW_SIZE = (1280, 800)      # used only when FULLSCREEN is False
PRACTICE = True                # short practice round with feedback before each task
ITI_MS = (400, 700)            # random fixation cross (+) between trials, min-max in ms

# -------------------------------------------------------------------- files
# project root: <project>/data
DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "data"))
TEAM_FILE = "cognitive_tests_team_results.xlsx"   # rebuilt from all participant files
ORDER_FILE = "test_order.json"                    # last chosen test order (kept between sessions)

# Default test order: memory tasks first, then inhibitory-control tasks, Maze last
DEFAULT_ORDER = ["Digit span", "Corsi", "Go-NoGo", "Stroop", "Flanker", "Maze"]

# -------------------------------------------------------------------- tasks
# Maze: (grid size, number of mazes) per difficulty level, easy -> hard
MAZE_LEVELS = [(7, 1), (10, 1), (13, 1)]
MAZE_TIME_LIMIT_S = 30
MAZE_BRANCHING = 0.25          # 0 = long single corridors, higher = more side branches / dead ends
MAZE_LOOPS = 0.05              # share of inner walls removed -> creates alternative routes
MAZE_MIN_PATH_FACTOR = 1.5     # solution must be >= this x the straight-line distance

# Digit span (forward): adaptive, 2 trials per length, stops after 2 errors at one length
DIGIT_START_LEN = 3
DIGIT_MAX_LEN = 9
DIGIT_SHOW_MS = 800
DIGIT_GAP_MS = 200

# Stroop
STROOP_TRIALS = 24             # half congruent, half incongruent
STROOP_RESPONSE_WINDOW_MS = 2000

# Go/No-Go
GONOGO_TRIALS = 40
GONOGO_GO_PROPORTION = 0.75
GONOGO_STIM_MS = 500           # how long the shape stays on screen
GONOGO_RESPONSE_WINDOW_MS = 1000

# Corsi block-tapping: adaptive like digit span
CORSI_START_LEN = 3
CORSI_MAX_LEN = 9
CORSI_SHOW_MS = 700
CORSI_GAP_MS = 300

# Flanker
FLANKER_TRIALS = 24            # half congruent, half incongruent
FLANKER_RESPONSE_WINDOW_MS = 2000

# -------------------------------------------------------------------- columns
# first columns of every trial sheet / of the Summary sheet
COMMON_COLUMNS = ["Participant", "Group", "Test position (1-6)", "Trial"]
SUMMARY_BASE_COLUMNS = ["Participant", "Group", "Date and time", "Test order",
                        "Test order mode", "Finished all tests"]

# -------------------------------------------------------------------- colours
BG = (30, 30, 30)
WHITE = (235, 235, 235)
GREY = (150, 150, 150)
YELLOW = (240, 210, 50)
GREEN = (40, 190, 70)
RED = (220, 50, 50)
ORANGE = (240, 150, 40)
BLUE = (60, 100, 220)
