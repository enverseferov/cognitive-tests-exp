"""Main logic: participant setup, test order and running the tests.

    uv run cognitive-battery [--only TEST ...]   -> Battery(...).run()
    uv run merge-battery                         -> rebuild the team results file
"""

import argparse
import random
from datetime import datetime

import pygame

from . import config
from .results import ResultsWriter, build_team_file, existing_participants, load_order, save_order
from .tasks import TEST_CLASSES, TEST_NAMES
from .ui import QuitBattery, Screen


class Battery:
    def __init__(self, only=None):
        self.only = list(dict.fromkeys(only)) if only else None  # run only these tests, None = all
        self.ui = Screen()
        self.results = None        # ResultsWriter, created once the participant is confirmed

    def planned(self, order):
        """Tests that will actually run, in order (respects --only)."""
        if not self.only:
            return list(order)
        return [n for n in order if n in self.only] + [n for n in self.only if n not in order]

    def ask_session(self):
        """Participant number, group and test order -> (participant, group, order, order mode)."""
        order, mode = load_order()
        while True:
            pid = str(int(self.ui.text_input("Enter participant number:")))   # "007" -> "7"
            group = self.ui.choose("Select group:\n\n1 = Control\n2 = Experiment",
                                   {pygame.K_1: "control", pygame.K_KP1: "control",
                                    pygame.K_2: "experiment", pygame.K_KP2: "experiment"})
            warning = ""
            if pid in existing_participants():
                warning = "\n\nWARNING: this participant number already has data!"
            while True:
                lines = "\n".join(f"{i}. {n}" for i, n in enumerate(self.planned(order), 1))
                action = self.ui.choose(
                    f"Participant: {pid}\nGroup: {group}{warning}\n\n"
                    f"Test order ({mode}):\n{lines}\n\n"
                    "SPACE = start        R = re-enter\n"
                    "S = shuffle order        D = default order",
                    {pygame.K_SPACE: "start", pygame.K_r: "re-enter",
                     pygame.K_s: "shuffle", pygame.K_d: "default"})
                if action == "shuffle":
                    new = list(order)
                    while new == order:              # always show a different order
                        random.shuffle(new)
                    order, mode = new, "shuffled"
                    save_order(order, mode)
                elif action == "default":
                    order, mode = list(config.DEFAULT_ORDER), "default"
                    save_order(order, mode)
                else:
                    break
            if action == "start":
                return int(pid), group, self.planned(order), mode

    def run(self):
        ui = self.ui
        try:
            ui.show_mouse(False)
            participant, group, order, mode = self.ask_session()
            results = self.results = ResultsWriter(participant, group, order, mode)
            tests = {cls.name: cls(ui, results) for cls in TEST_CLASSES}
            results.tests = list(tests.values())   # all of them, so Summary has every column
            results.save()

            n = len(order)
            ui.message(f"Welcome!\n\nYou will complete {n} short task{'s' if n > 1 else ''}.\n"
                       "Each task starts with instructions and a short practice.\n\n"
                       "Please keep your hands near the keyboard.")
            for i, name in enumerate(order, 1):
                results.current_pos = i
                start = datetime.now()
                print(f"{i}. {name}: started {start:%H:%M:%S}")
                completed = False
                try:
                    tests[name].run()
                    completed = True
                finally:                         # also log a test stopped with ESC
                    end = datetime.now()
                    print(f"{i}. {name}: {'finished' if completed else 'stopped'} {end:%H:%M:%S}")
                    results.log_test(i, name, start, end, completed)
                if i < n:
                    ui.message(f"Task {i} of {n} finished.\n\nTake a short breath.")
            results.finished = True
            ui.message("All tasks are finished.\n\nThank you for participating!",
                       footer="Press SPACE to exit")
        except QuitBattery:
            print("Stopped early with ESC.")
        finally:
            ui.close()
            if self.results:
                self.results.save()
                print(f"Data saved to: {self.results.path}")
                try:
                    team_path, n_files, _ = build_team_file()
                    print(f"Team results ({n_files} sessions): {team_path}")
                except Exception as e:   # the participant file is already safe
                    print(f"WARNING: team file not rebuilt ({e}). Run: uv run merge-battery")


def main() -> None:
    ap = argparse.ArgumentParser(description="Cognitive test battery")
    ap.add_argument("--only", nargs="+", choices=TEST_NAMES, metavar="TEST",
                    help="run only these tests / запустить только эти тесты: " + ", ".join(TEST_NAMES))
    Battery(only=ap.parse_args().only).run()


def merge_main() -> None:
    """uv run merge-battery  ->  rebuild data/cognitive_tests_team_results.xlsx."""
    path, n, skipped = build_team_file()
    print(f"{n} participant file(s) -> {path}" + (f", {len(skipped)} skipped" if skipped else ""))


if __name__ == "__main__":
    main()
