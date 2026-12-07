"""Main logic: participant setup, test order and running the tests.

    uv run cognitive-battery [--label control|experiment] [--order 3,1,2,6,5,4] [--only TEST ...]
                                                 -> Battery(...).run()
    uv run merge-battery                         -> rebuild the team results file
"""

import argparse
import random
import re
from datetime import datetime

import pygame

from . import config
from .results import ResultsWriter, build_team_file, existing_participants, load_order, save_order
from .tasks import TEST_CLASSES, TEST_NAMES
from .ui import QuitBattery, Screen


def parse_order(text):
    """Test order typed by hand -> list of test names, or raise ValueError.

    Accepts the numbers of the tests in the DEFAULT order (1 = Digit span ... 6 = Maze),
    with or without separators ("312654", "3,1,2,6,5,4", "3 1 2 6 5 4"),
    or the test names separated by commas ("Stroop, Flanker, Maze, ...")."""
    default = config.DEFAULT_ORDER
    text = text.strip()
    if re.fullmatch(r"[\d\s,;>-]+", text):
        digits = re.findall(r"\d+", text)
        if len(digits) == 1 and len(digits[0]) > 1:   # "312654" without separators
            digits = list(digits[0])
        if not all(1 <= int(d) <= len(default) for d in digits):
            raise ValueError(f"numbers must be 1-{len(default)}")
        order = [default[int(d) - 1] for d in digits]
    else:
        by_lower = {n.lower(): n for n in default}
        parts = [p.strip().lower() for p in re.split(r"[,;>]", text) if p.strip()]
        unknown = [p for p in parts if p not in by_lower]
        if unknown:
            raise ValueError(f"unknown test(s): {', '.join(unknown)}")
        order = [by_lower[p] for p in parts]
    if sorted(order) != sorted(default):
        raise ValueError(f"give every test exactly once ({len(default)} tests)")
    return order


def order_legend(per_line=None):
    items = [f"{i} = {n}" for i, n in enumerate(config.DEFAULT_ORDER, 1)]
    if not per_line:
        return ", ".join(items)
    return "\n".join("     ".join(items[i:i + per_line]) for i in range(0, len(items), per_line))


class Battery:
    def __init__(self, only=None, group=None):
        self.only = list(dict.fromkeys(only)) if only else None  # run only these tests, None = all
        self.group = group         # "control" / "experiment" from --label, None = ask on screen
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
            group = self.group or self.ui.choose(
                "Select group:\n\n1 = Control\n2 = Experiment",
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
                    "S = shuffle order        D = default order        O = type order",
                    {pygame.K_SPACE: "start", pygame.K_r: "re-enter",
                     pygame.K_s: "shuffle", pygame.K_d: "default", pygame.K_o: "type"})
                if action == "shuffle":
                    new = list(order)
                    while new == order:              # always show a different order
                        random.shuffle(new)
                    order, mode = new, "shuffled"
                    save_order(order, mode)
                elif action == "type":
                    order, mode = self.type_order()
                elif action == "default":
                    order, mode = list(config.DEFAULT_ORDER), "default"
                    save_order(order, mode)
                else:
                    break
            if action == "start":
                return int(pid), group, self.planned(order), mode

    def type_order(self):
        """Researcher types the order as test numbers (to match the order used on another computer)."""
        error = ""
        while True:
            text = self.ui.text_input(
                f"{error}Type the test order as numbers, e.g. 312654\n\n{order_legend(per_line=3)}",
                max_len=len(config.DEFAULT_ORDER), prompt_offset=170)
            try:
                new = parse_order(text)
            except ValueError as e:
                error = f"Invalid order: {e}\n\n"
                continue
            save_order(new, "manual")
            return new, "manual"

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
    ap.add_argument("--label", choices=["control", "experiment"],
                    help="group of the session (used in the file name); if omitted it is asked on screen / "
                         "группа сессии (в имени файла); если не указана — спрашивается на экране")
    ap.add_argument("--order", metavar="ORDER",
                    help="test order typed by hand, saved for the next sessions on this computer: numbers of "
                         f"the default order ({order_legend()}), e.g. 312654 or 3,1,2,6,5,4, or test names "
                         "separated by commas / порядок тестов вручную")
    args = ap.parse_args()
    if args.order:
        try:
            save_order(parse_order(args.order), "manual")
        except ValueError as e:
            ap.error(f"--order: {e}")
    Battery(only=args.only, group=args.label).run()


def merge_main() -> None:
    """uv run merge-battery  ->  rebuild data/cognitive_tests_team_results.xlsx."""
    path, n, skipped = build_team_file()
    print(f"{n} participant file(s) -> {path}" + (f", {len(skipped)} skipped" if skipped else ""))


if __name__ == "__main__":
    main()
