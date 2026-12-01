"""Go/No-Go: press SPACE for a green circle, do nothing for a red square."""

import random

import pygame

from .. import config
from ..config import GREEN, RED
from .base import CognitiveTest, mean_rt, pct

TRIAL_TYPE = "Trial type (go=green circle, nogo=red square)"


class GoNoGoTest(CognitiveTest):
    name = "Go-NoGo"
    columns = [TRIAL_TYPE, "Pressed SPACE (1/0)", "Outcome", "Correct (1/0)", "Reaction time (ms)"]
    summary_columns = ["Go/No-Go: hit rate (%)", "Go/No-Go: false alarm rate (%)",
                       "Go/No-Go: mean RT hits (ms)"]

    def run(self):
        self.ui.message("GO / NO-GO TASK\n\nGREEN CIRCLE  ->  press SPACE as fast as possible\n"
                        "RED SQUARE  ->  do NOT press anything")
        self.practice_then_start(lambda: self.run_trials(self.make_trials(6), True))
        self.run_trials(self.make_trials(config.GONOGO_TRIALS), False)

    @staticmethod
    def make_trials(n):
        n_go = round(n * config.GONOGO_GO_PROPORTION)
        trials = ["go"] * n_go + ["nogo"] * (n - n_go)
        random.shuffle(trials)
        return trials

    def run_trials(self, trials, practice):
        ui = self.ui
        for i, cond in enumerate(trials, 1):
            ui.iti()
            ui.clear()
            if cond == "go":
                pygame.draw.circle(ui.surface, GREEN, (ui.W // 2, ui.H // 2), 90)
            else:
                pygame.draw.rect(ui.surface, RED, pygame.Rect(ui.W // 2 - 85, ui.H // 2 - 85, 170, 170))
            ui.flip()
            key, rt = ui.wait_response([pygame.K_SPACE], config.GONOGO_RESPONSE_WINDOW_MS,
                                       stim_ms=config.GONOGO_STIM_MS)
            pressed = int(key is not None)
            correct = int(pressed == (cond == "go"))
            if practice:
                ui.feedback(correct, too_slow=(cond == "go" and not pressed))
                continue
            if cond == "go":
                outcome = "hit" if pressed else "miss"
            else:
                outcome = "false alarm" if pressed else "correct rejection"
            self.record(i, **{
                TRIAL_TYPE: cond, "Pressed SPACE (1/0)": pressed, "Outcome": outcome,
                "Correct (1/0)": correct, "Reaction time (ms)": rt if rt is not None else ""})

    def summary(self):
        go = [r for r in self.rows if r[TRIAL_TYPE] == "go"]
        nogo = [r for r in self.rows if r[TRIAL_TYPE] == "nogo"]
        return {
            "Go/No-Go: hit rate (%)": pct([r["Pressed SPACE (1/0)"] for r in go]),
            "Go/No-Go: false alarm rate (%)": pct([r["Pressed SPACE (1/0)"] for r in nogo]),
            "Go/No-Go: mean RT hits (ms)": mean_rt([r["Reaction time (ms)"] for r in go
                                                    if r["Pressed SPACE (1/0)"]]),
        }
