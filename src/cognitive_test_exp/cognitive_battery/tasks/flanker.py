"""Flanker: respond to the direction of the middle arrow."""

import random

import pygame

from .. import config
from .base import CognitiveTest, conflict_columns, conflict_summary

KEYMAP = {pygame.K_LEFT: "left", pygame.K_RIGHT: "right"}
SYMBOL = {"left": "<", "right": ">"}


class FlankerTest(CognitiveTest):
    name = "Flanker"
    columns = ["Condition", "Arrows shown", "Middle arrow (correct answer)", "Response",
               "Correct (1/0)", "Reaction time (ms)"]
    summary_columns = conflict_columns("Flanker")

    def run(self):
        self.ui.message("FLANKER TASK\n\nYou will see a row of arrows.\n"
                        "Respond to the direction of the MIDDLE arrow only.\n\n"
                        "LEFT ARROW key = middle arrow points left\n"
                        "RIGHT ARROW key = middle arrow points right")
        self.practice_then_start(lambda: self.run_trials(self.make_trials(4), True))
        self.run_trials(self.make_trials(config.FLANKER_TRIALS), False)

    @staticmethod
    def make_trials(n):
        trials = []
        for i in range(n):
            target = random.choice(["left", "right"])
            cond = "congruent" if i < n // 2 else "incongruent"
            flank = target if cond == "congruent" else ("right" if target == "left" else "left")
            trials.append((SYMBOL[flank] * 2 + SYMBOL[target] + SYMBOL[flank] * 2, target, cond))
        random.shuffle(trials)
        return trials

    def run_trials(self, trials, practice):
        ui = self.ui
        for i, (stim, target, cond) in enumerate(trials, 1):
            ui.iti()
            ui.clear()
            ui.draw_text(stim, 100)
            ui.flip()
            key, rt = ui.wait_response(list(KEYMAP), config.FLANKER_RESPONSE_WINDOW_MS)
            response = KEYMAP.get(key, "no response")
            correct = int(response == target)
            if practice:
                ui.feedback(correct, too_slow=key is None)
                continue
            self.record(i, **{
                "Condition": cond, "Arrows shown": stim, "Middle arrow (correct answer)": target,
                "Response": response, "Correct (1/0)": correct,
                "Reaction time (ms)": rt if rt is not None else ""})

    def summary(self):
        return conflict_summary("Flanker", self.rows)
