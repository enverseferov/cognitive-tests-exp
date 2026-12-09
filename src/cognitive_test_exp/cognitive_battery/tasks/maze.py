"""Maze: move a dot through a random maze with the arrow keys."""

import random
import time
from collections import deque

import pygame

from .. import config
from ..config import GREEN, GREY, WHITE, YELLOW
from .base import CognitiveTest

DIRS = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "W": (0, -1)}
OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}
KEYMOVE = {pygame.K_UP: "N", pygame.K_DOWN: "S", pygame.K_LEFT: "W", pygame.K_RIGHT: "E"}


class MazeTest(CognitiveTest):
    name = "Maze"
    columns = ["Difficulty level (1=easy)", "Maze size (cells per side)",
               "Completed (1=yes, 0=time out)", "Time (s)", "Moves made",
               "Shortest possible moves", "Extra moves", "Wall bumps"]
    summary_columns = ["Maze: mazes completed", "Maze: total time (s)", "Maze: total wall bumps",
                       "Maze: total extra moves (completed mazes)"]

    def run(self):
        self.ui.message("MAZE TASK\n\nUse the ARROW KEYS to move the yellow dot\n"
                        "to the green square as quickly as possible.\n\n"
                        "The mazes get bigger as you go.\n"
                        f"You have {config.MAZE_TIME_LIMIT_S} seconds per maze.")
        self.practice_then_start(lambda: self.trial(5, 0, 0, practice=True))
        trial = 0
        for level, (size, count) in enumerate(config.MAZE_LEVELS, 1):
            for _ in range(count):
                trial += 1
                self.trial(size, level, trial)

    def summary(self):
        rows = self.rows
        if not rows:
            return {}
        extra = [r["Extra moves"] for r in rows if r["Extra moves"] != ""]
        return {
            "Maze: mazes completed": sum(r["Completed (1=yes, 0=time out)"] for r in rows),
            "Maze: total time (s)": round(sum(r["Time (s)"] for r in rows), 2),
            "Maze: total wall bumps": sum(r["Wall bumps"] for r in rows),
            "Maze: total extra moves (completed mazes)": sum(extra) if extra else "",
        }

    # ------------------------------------------------------------------ maze logic
    @staticmethod
    def generate(n):
        """Random maze with branching paths, dead ends and more than one route to the goal.
        Returns {cell: set of open sides}. Mazes whose solution is too direct are rejected."""
        for _ in range(500):
            maze = {(r, c): set() for r in range(n) for c in range(n)}
            cells, visited = [(0, 0)], {(0, 0)}
            # 'growing tree': mostly extends the newest corridor,
            # sometimes branches off from a random earlier cell
            while cells:
                i = random.randrange(len(cells)) if random.random() < config.MAZE_BRANCHING else len(cells) - 1
                r, c = cells[i]
                options = [(d, (r + dr, c + dc)) for d, (dr, dc) in DIRS.items()
                           if (r + dr, c + dc) in maze and (r + dr, c + dc) not in visited]
                if options:
                    d, nxt = random.choice(options)
                    maze[(r, c)].add(d)
                    maze[nxt].add(OPPOSITE[d])
                    visited.add(nxt)
                    cells.append(nxt)
                else:
                    cells.pop(i)
            # knock out some extra walls -> loops (several possible routes)
            walls = [((r, c), d) for (r, c) in maze for d in ("E", "S")
                     if d not in maze[(r, c)] and (r + DIRS[d][0], c + DIRS[d][1]) in maze]
            for (r, c), d in random.sample(walls, int(len(walls) * config.MAZE_LOOPS)):
                maze[(r, c)].add(d)
                maze[(r + DIRS[d][0], c + DIRS[d][1])].add(OPPOSITE[d])

            shortest = MazeTest.shortest_path(maze, n)
            if (shortest >= config.MAZE_MIN_PATH_FACTOR * 2 * (n - 1)
                    and MazeTest.has_alternative_route(maze, n)):
                return maze
        return maze

    @staticmethod
    def has_alternative_route(maze, n):
        """True if the goal can still be reached after blocking some step of the shortest route."""
        start, goal = (0, 0), (n - 1, n - 1)
        prev, queue = {start: None}, deque([start])
        while queue:
            cell = queue.popleft()
            for d in maze[cell]:
                nxt = (cell[0] + DIRS[d][0], cell[1] + DIRS[d][1])
                if nxt not in prev:
                    prev[nxt] = cell
                    queue.append(nxt)
        route, cell = [], goal
        while cell is not None:
            route.append(cell)
            cell = prev[cell]
        for a, b in zip(route, route[1:]):
            seen, queue = {start}, deque([start])
            while queue:
                cell = queue.popleft()
                for d in maze[cell]:
                    nxt = (cell[0] + DIRS[d][0], cell[1] + DIRS[d][1])
                    if {cell, nxt} == {a, b} or nxt in seen:
                        continue
                    seen.add(nxt)
                    queue.append(nxt)
            if goal in seen:
                return True
        return False

    @staticmethod
    def shortest_path(maze, n):
        """Minimum number of moves from start to goal (breadth-first search)."""
        start, goal = (0, 0), (n - 1, n - 1)
        dist, queue = {start: 0}, deque([start])
        while queue:
            cell = queue.popleft()
            if cell == goal:
                return dist[cell]
            for d in maze[cell]:
                nxt = (cell[0] + DIRS[d][0], cell[1] + DIRS[d][1])
                if nxt not in dist:
                    dist[nxt] = dist[cell] + 1
                    queue.append(nxt)
        return None

    # ------------------------------------------------------------------ drawing / trial
    def draw(self, maze, n, pos, time_left):
        ui, surf = self.ui, self.ui.surface
        ui.clear()
        cs = min((ui.W - 100) // n, (ui.H - 140) // n)
        ox, oy = (ui.W - cs * n) // 2, (ui.H - cs * n) // 2 + 25
        goal = pygame.Rect(ox + (n - 1) * cs, oy + (n - 1) * cs, cs, cs).inflate(-cs // 4, -cs // 4)
        pygame.draw.rect(surf, GREEN, goal)
        pygame.draw.circle(surf, YELLOW, (ox + pos[1] * cs + cs // 2, oy + pos[0] * cs + cs // 2),
                           max(4, cs // 3))
        for (r, c), opens in maze.items():
            x, y = ox + c * cs, oy + r * cs
            if "N" not in opens:
                pygame.draw.line(surf, WHITE, (x, y), (x + cs, y), 3)
            if "S" not in opens:
                pygame.draw.line(surf, WHITE, (x, y + cs), (x + cs, y + cs), 3)
            if "W" not in opens:
                pygame.draw.line(surf, WHITE, (x, y), (x, y + cs), 3)
            if "E" not in opens:
                pygame.draw.line(surf, WHITE, (x + cs, y), (x + cs, y + cs), 3)
        ui.draw_text(f"Time left: {max(0, time_left):.0f} s", 26, GREY, y=28)
        ui.flip()

    def trial(self, n, level, trial, practice=False):
        maze = self.generate(n)
        optimal = self.shortest_path(maze, n)
        pos, moves, bumps, completed = (0, 0), 0, 0, 0
        self.ui.fixation(600)
        pygame.event.clear()
        onset = time.perf_counter()
        while True:
            elapsed = time.perf_counter() - onset
            if elapsed >= config.MAZE_TIME_LIMIT_S:
                break
            for e in self.ui.events():
                if e.type == pygame.KEYDOWN and e.key in KEYMOVE:
                    d = KEYMOVE[e.key]
                    if d in maze[pos]:
                        pos = (pos[0] + DIRS[d][0], pos[1] + DIRS[d][1])
                        moves += 1
                    else:
                        bumps += 1
            if pos == (n - 1, n - 1):
                completed = 1
                break
            self.draw(maze, n, pos, config.MAZE_TIME_LIMIT_S - elapsed)
            self.ui.clock.tick(120)
        duration = round(time.perf_counter() - onset, 2)
        if practice:
            self.ui.feedback(completed, too_slow=not completed)
            return
        self.record(trial, **{
            "Difficulty level (1=easy)": level, "Maze size (cells per side)": n,
            "Completed (1=yes, 0=time out)": completed, "Time (s)": duration,
            "Moves made": moves, "Shortest possible moves": optimal,
            "Extra moves": max(0, moves - optimal) if completed else "",
            "Wall bumps": bumps})
