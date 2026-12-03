"""Screen: the pygame window plus text, input and timing helpers shared by all tests."""

import random
import time

import pygame

from . import config
from .config import BG, GREEN, GREY, ORANGE, RED, WHITE, YELLOW


class QuitBattery(Exception):
    """Raised when ESC is pressed or the window is closed."""


class Screen:
    def __init__(self):
        pygame.init()
        if config.FULLSCREEN:
            self.surface = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.surface = pygame.display.set_mode(config.WINDOW_SIZE)
        pygame.display.set_caption("Cognitive Test Battery")
        self.W, self.H = self.surface.get_size()
        self.clock = pygame.time.Clock()
        self._fonts = {}

    # ------------------------------------------------------------------ basics
    @staticmethod
    def close():
        pygame.quit()

    @staticmethod
    def show_mouse(visible):
        pygame.mouse.set_visible(visible)

    @staticmethod
    def flip():
        pygame.display.flip()

    def clear(self):
        self.surface.fill(BG)

    def font(self, size):
        if size not in self._fonts:
            self._fonts[size] = pygame.font.SysFont("arial", size)
        return self._fonts[size]

    @staticmethod
    def events():
        """pygame events; raises QuitBattery on ESC / window close."""
        events = pygame.event.get()
        for e in events:
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                raise QuitBattery
        return events

    def draw_text(self, text, size=32, color=WHITE, y=None):
        """Draw (multi-line) text centred horizontally; y = centre of the block."""
        font = self.font(size)
        lines = text.split("\n")
        line_h = font.get_linesize()
        top = (self.H - line_h * len(lines)) // 2 if y is None else y - line_h * len(lines) // 2
        for i, line in enumerate(lines):
            surf = font.render(line, True, color)
            self.surface.blit(surf, surf.get_rect(center=(self.W // 2, top + i * line_h + line_h // 2)))

    # ------------------------------------------------------------------ timing
    def wait(self, ms):
        """Wait while still allowing ESC to quit."""
        end = time.perf_counter() + ms / 1000
        while time.perf_counter() < end:
            self.events()
            self.clock.tick(500)

    def blank(self, ms):
        self.clear()
        self.flip()
        self.wait(ms)

    def fixation(self, ms):
        self.clear()
        self.draw_text("+", 60)
        self.flip()
        self.wait(ms)

    def iti(self):
        self.fixation(random.randint(*config.ITI_MS))

    # ------------------------------------------------------------------ screens
    def message(self, text, size=30, footer="Press SPACE to continue"):
        self.clear()
        self.draw_text(text, size)
        if footer:
            self.draw_text(footer, 24, GREY, y=self.H - 60)
        self.flip()
        pygame.event.clear()
        while True:
            for e in self.events():
                if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE:
                    return
            self.clock.tick(60)

    def choose(self, text, options):
        """Show text and wait for one of the keys in `options` (dict key -> value)."""
        self.clear()
        self.draw_text(text, 32)
        self.flip()
        pygame.event.clear()
        while True:
            for e in self.events():
                if e.type == pygame.KEYDOWN and e.key in options:
                    return options[e.key]
            self.clock.tick(60)

    def text_input(self, prompt, max_len=12, prompt_offset=80):
        """Let the user type digits; ENTER confirms, BACKSPACE deletes.
        prompt_offset = how far above the centre the prompt is drawn (bigger for long prompts)."""
        text = ""
        pygame.event.clear()
        while True:
            self.clear()
            self.draw_text(prompt, 32, y=self.H // 2 - prompt_offset)
            self.draw_text(text + "_", 52, YELLOW, y=self.H // 2 + 20)
            self.draw_text("Press ENTER to confirm", 24, GREY, y=self.H - 60)
            self.flip()
            for e in self.events():
                if e.type != pygame.KEYDOWN:
                    continue
                if e.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and text:
                    return text
                if e.key == pygame.K_BACKSPACE:
                    text = text[:-1]
                elif getattr(e, "unicode", "") and e.unicode.isdigit() and len(text) < max_len:
                    text += e.unicode
            self.clock.tick(60)

    def wait_response(self, keys, timeout_ms, stim_ms=None):
        """Call directly after the stimulus is shown (flip).
        Returns (key, rt_ms), or (None, None) if no response within timeout_ms.
        If stim_ms is given, the screen is cleared after that time."""
        pygame.event.clear(pygame.KEYDOWN)       # ignore key presses made before onset
        onset = time.perf_counter()
        cleared = False
        while True:
            for e in self.events():
                if e.type == pygame.KEYDOWN and e.key in keys:
                    return e.key, round((time.perf_counter() - onset) * 1000, 1)
            elapsed = (time.perf_counter() - onset) * 1000
            if stim_ms and not cleared and elapsed >= stim_ms:
                self.clear()
                self.flip()
                cleared = True
            if elapsed >= timeout_ms:
                return None, None
            self.clock.tick(1000)

    def feedback(self, correct, too_slow=False):
        if too_slow:
            text, col = "Too slow!", ORANGE
        elif correct:
            text, col = "Correct", GREEN
        else:
            text, col = "Wrong", RED
        self.clear()
        self.draw_text(text, 44, col)
        self.flip()
        self.wait(600)
