"""Corsi block-tapping (sequence tiles): blocks light up, click them in the same order."""

import random
import time

import pygame

from .. import config
from ..config import BLUE, GREY, YELLOW
from .base import SpanTest

# block positions (relative coordinates, 0-1), spread irregularly
POSITIONS = [(0.15, 0.25), (0.55, 0.15), (0.80, 0.30), (0.30, 0.45), (0.60, 0.50),
             (0.85, 0.65), (0.12, 0.75), (0.40, 0.80), (0.70, 0.88)]


class CorsiTest(SpanTest):
    name = "Corsi"
    columns = ["Sequence length", "Blocks shown (in order)", "Blocks clicked (in order)",
               "Correct (1/0)", "Response time (s)"]
    summary_columns = ["Corsi: longest correct sequence"]
    instructions = ("BLOCK SEQUENCE TASK\n\nSome blocks will light up one after another.\n"
                    "Afterwards, CLICK the blocks with the mouse\nin the SAME order.\n\n"
                    "The sequences get longer as you go.")
    start_len = config.CORSI_START_LEN
    max_len = min(config.CORSI_MAX_LEN, len(POSITIONS))
    practice_len = 2

    def __init__(self, ui, results):
        super().__init__(ui, results)
        self.rects = []

    def run(self):
        self.rects = self.make_rects()
        self.ui.show_mouse(True)
        try:
            super().run()
        finally:
            self.ui.show_mouse(False)

    def make_rects(self):
        W, H = self.ui.W, self.ui.H
        size = int(min(W, H) * 0.1)
        rects = []
        for nx, ny in POSITIONS:
            r = pygame.Rect(0, 0, size, size)
            r.center = (int(W * 0.15 + nx * W * 0.7), int(H * 0.12 + ny * H * 0.7))
            rects.append(r)
        return rects

    def draw(self, lit=None, text=""):
        self.ui.clear()
        for i, r in enumerate(self.rects):
            pygame.draw.rect(self.ui.surface, YELLOW if i == lit else BLUE, r, border_radius=8)
        if text:
            self.ui.draw_text(text, 26, GREY, y=30)
        self.ui.flip()

    def trial(self, length, trial, practice=False):
        ui = self.ui
        seq = random.sample(range(len(self.rects)), length)
        self.draw(text="Watch")
        ui.wait(1000)
        for b in seq:
            self.draw(lit=b, text="Watch")
            ui.wait(config.CORSI_SHOW_MS)
            self.draw(text="Watch")
            ui.wait(config.CORSI_GAP_MS)

        prompt = "Click the blocks in the same order"
        pygame.event.clear()
        onset = time.perf_counter()
        clicks, lit, lit_until, duration = [], None, 0.0, None
        while len(clicks) < length or time.perf_counter() < lit_until:
            for e in ui.events():
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and len(clicks) < length:
                    for i, r in enumerate(self.rects):
                        if r.collidepoint(e.pos):
                            clicks.append(i)
                            lit, lit_until = i, time.perf_counter() + 0.2
                            if len(clicks) == length:
                                duration = round(time.perf_counter() - onset, 2)
                            break
            self.draw(lit if time.perf_counter() < lit_until else None, prompt)
            ui.clock.tick(120)

        correct = int(clicks == seq)
        if practice:
            ui.feedback(correct)
            return correct
        self.record(trial, **{
            "Sequence length": length,
            "Blocks shown (in order)": "-".join(str(b + 1) for b in seq),
            "Blocks clicked (in order)": "-".join(str(b + 1) for b in clicks),
            "Correct (1/0)": correct, "Response time (s)": duration})
        return correct
