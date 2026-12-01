"""Base classes shared by all tests."""

from abc import ABC, abstractmethod
from statistics import mean

from .. import config


def pct(values):
    return round(100 * mean(values), 1) if values else ""


def mean_rt(values):
    return round(mean(values), 1) if values else ""


class CognitiveTest(ABC):
    """One test of the battery.

    Subclasses define:
        name             test name = sheet name in the workbooks
        columns          trial columns of that sheet (after the common ones)
        summary_columns  columns this test adds to the Summary sheet
        run()            instructions, practice and the real trials
        summary()        {summary column: value}, computed from self.rows
    """
    name = ""
    columns: list[str] = []
    summary_columns: list[str] = []

    def __init__(self, ui, results):
        self.ui = ui              # Screen
        self.results = results    # ResultsWriter (stores and saves the trials)

    @property
    def rows(self):
        """Trials of this test recorded so far (list of dicts)."""
        return self.results.data[self.name]

    def record(self, trial, **values):
        self.results.record(self.name, trial, **values)

    def practice_then_start(self, practice_fn):
        if not config.PRACTICE:
            return
        self.ui.message("Let's practise first.\nYou will get feedback after each answer.")
        practice_fn()
        self.ui.message("Practice finished.\n\nNow the real task begins (no feedback).\n"
                        "Respond as quickly and accurately as possible.")

    @abstractmethod
    def run(self):
        ...

    def summary(self):
        return {}


class SpanTest(CognitiveTest):
    """Adaptive memory span (digit span, Corsi): 2 trials per length,
    the length goes up while at least one of the two is correct."""
    instructions = ""
    start_len = 3
    max_len = 9
    practice_len = 3

    def __init__(self, ui, results):
        super().__init__(ui, results)
        self.best = ""            # longest correct sequence ("" = test not finished)

    @abstractmethod
    def trial(self, length, trial, practice=False):
        """Show one sequence, record it (unless practice); return 1 if correct else 0."""

    def run(self):
        self.ui.message(self.instructions)
        self.practice_then_start(lambda: self.trial(self.practice_len, 0, practice=True))
        length, trial, best = self.start_len, 0, 0
        while length <= self.max_len:
            results = []
            for _ in range(2):
                trial += 1
                results.append(self.trial(length, trial))
            if not any(results):
                break
            best = length
            length += 1
        self.best = best

    def summary(self):
        return {self.summary_columns[0]: self.best}


def conflict_columns(label):
    """Summary columns of a congruent / incongruent test (Stroop, Flanker)."""
    return [f"{label}: accuracy congruent (%)", f"{label}: accuracy incongruent (%)",
            f"{label}: mean RT congruent, correct trials (ms)",
            f"{label}: mean RT incongruent, correct trials (ms)",
            f"{label}: interference effect (ms)"]


def conflict_summary(label, rows):
    s, rts = {}, {}
    for cond in ("congruent", "incongruent"):
        cond_rows = [r for r in rows if r["Condition"] == cond]
        s[f"{label}: accuracy {cond} (%)"] = pct([r["Correct (1/0)"] for r in cond_rows])
        rts[cond] = mean_rt([r["Reaction time (ms)"] for r in cond_rows if r["Correct (1/0)"]])
        s[f"{label}: mean RT {cond}, correct trials (ms)"] = rts[cond]
    if rts["congruent"] != "" and rts["incongruent"] != "":
        s[f"{label}: interference effect (ms)"] = round(rts["incongruent"] - rts["congruent"], 1)
    return s
