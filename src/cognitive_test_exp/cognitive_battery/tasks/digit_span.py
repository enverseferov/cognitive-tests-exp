"""Digit span (digit memory): remember a sequence of digits and type it back."""

import random
import time

from .. import config
from .base import SpanTest


class DigitSpanTest(SpanTest):
    name = "Digit span"
    columns = ["Sequence length", "Digits shown", "Answer typed", "Correct (1/0)", "Answer time (s)"]
    summary_columns = ["Digit span: longest correct sequence"]
    instructions = ("DIGIT MEMORY TASK\n\nDigits will appear one at a time.\n"
                    "Remember them, then type them in the SAME order\nand press ENTER.\n\n"
                    "The sequences get longer as you go.")
    start_len = config.DIGIT_START_LEN
    max_len = config.DIGIT_MAX_LEN
    practice_len = 3

    def trial(self, length, trial, practice=False):
        ui = self.ui
        seq = [random.randint(0, 9)]
        while len(seq) < length:
            d = random.randint(0, 9)
            if d != seq[-1]:                        # no immediate repeats
                seq.append(d)
        ui.fixation(800)
        for d in seq:
            ui.clear()
            ui.draw_text(str(d), 140)
            ui.flip()
            ui.wait(config.DIGIT_SHOW_MS)
            ui.blank(config.DIGIT_GAP_MS)
        onset = time.perf_counter()
        answer = ui.text_input("Type the digits in the same order:", max_len=config.DIGIT_MAX_LEN + 2)
        duration = round(time.perf_counter() - onset, 2)
        target = "".join(map(str, seq))
        correct = int(answer == target)
        if practice:
            ui.feedback(correct)
            return correct
        self.record(trial, **{
            "Sequence length": length, "Digits shown": target, "Answer typed": answer,
            "Correct (1/0)": correct, "Answer time (s)": duration})
        return correct
