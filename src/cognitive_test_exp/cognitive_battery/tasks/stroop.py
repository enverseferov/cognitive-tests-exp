"""Stroop: name the INK colour of a colour word."""

import random

import pygame

from .. import config
from ..config import GREY
from .base import CognitiveTest, conflict_columns, conflict_summary

COLORS = {          # word: (ink colour, response key)
    "RED": ((220, 40, 40), pygame.K_r),
    "GREEN": ((40, 190, 60), pygame.K_g),
    "BLUE": ((60, 110, 240), pygame.K_b),
    "YELLOW": ((235, 210, 40), pygame.K_y),
}
LEGEND = "R = red      G = green      B = blue      Y = yellow"


class StroopTest(CognitiveTest):
    name = "Stroop"
    columns = ["Condition", "Word shown", "Ink colour (correct answer)", "Response",
               "Correct (1/0)", "Reaction time (ms)"]
    summary_columns = conflict_columns("Stroop")

    def run(self):
        self.ui.message("STROOP TASK\n\nA colour word appears in coloured ink.\n"
                        "Respond to the INK COLOUR, not to the word.\n\n" + LEGEND)
        self.practice_then_start(lambda: self.run_trials(self.make_trials(4), True))
        self.run_trials(self.make_trials(config.STROOP_TRIALS), False)

    @staticmethod
    def make_trials(n):
        names = list(COLORS)
        trials = []
        for i in range(n):
            word = random.choice(names)
            if i < n // 2:
                trials.append((word, word, "congruent"))
            else:
                trials.append((word, random.choice([c for c in names if c != word]), "incongruent"))
        random.shuffle(trials)
        return trials

    def run_trials(self, trials, practice):
        ui = self.ui
        keymap = {key: name for name, (_, key) in COLORS.items()}
        for i, (word, ink, cond) in enumerate(trials, 1):
            ui.iti()
            ui.clear()
            ui.draw_text(word, 90, COLORS[ink][0])
            ui.draw_text(LEGEND, 22, GREY, y=ui.H - 50)
            ui.flip()
            key, rt = ui.wait_response(list(keymap), config.STROOP_RESPONSE_WINDOW_MS)
            response = keymap.get(key, "no response")
            correct = int(response == ink)
            if practice:
                ui.feedback(correct, too_slow=key is None)
                continue
            self.record(i, **{
                "Condition": cond, "Word shown": word, "Ink colour (correct answer)": ink,
                "Response": response, "Correct (1/0)": correct,
                "Reaction time (ms)": rt if rt is not None else ""})

    def summary(self):
        return conflict_summary("Stroop", self.rows)
