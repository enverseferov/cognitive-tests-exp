"""Everything written to disk: participant workbook, timing CSV, team results file, test order."""

import csv
import json
import os
import re
from datetime import datetime

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

from ..filenames import session_file_stem
from . import config
from .tasks import TEST_CLASSES

# sheet name -> column headers (what each data point is)
SHEETS = {
    "Summary": config.SUMMARY_BASE_COLUMNS + [c for t in TEST_CLASSES for c in t.summary_columns],
    **{t.name: config.COMMON_COLUMNS + t.columns for t in TEST_CLASSES},
}
# cognitive_<group>_battery_<YYYYMMDD>_<HHMMSS>_P<number>.xlsx  (current name)
PARTICIPANT_FILE_RE = re.compile(
    r"^cognitive_(?P<group>control|experiment)_battery_(?P<stamp>\d{8}_\d{6})_P(?P<pid>\d+)\.xlsx$")
# P<number>_<group>_<YYYYMMDD>_<HHMMSS>.xlsx  (old name, still read when the team file is rebuilt)
OLD_PARTICIPANT_FILE_RE = re.compile(r"^P(?P<pid>\d+)_(?P<group>control|experiment)_(?P<stamp>\d{8}_\d{6})\.xlsx$")


# =============================================================================
# Excel helpers
# =============================================================================
def add_sheet(wb, name):
    ws = wb.create_sheet(name)
    ws.append(SHEETS[name])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for i, header in enumerate(SHEETS[name], 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = max(12, min(len(header) + 2, 45))
    ws.freeze_panes = "A2"
    return ws


def new_workbook():
    wb = Workbook()
    wb.remove(wb.active)
    for name in SHEETS:
        add_sheet(wb, name)
    return wb


def append_rows(wb, data):
    """data = {sheet name: list of row dicts}.
    Values are written under the sheet's EXISTING header; columns missing from it (also ones
    that only exist in older participant files) are added at the end, so nothing is dropped
    or shifted."""
    for name, rows in data.items():
        ws = wb[name] if name in wb.sheetnames else add_sheet(wb, name)
        header = [c.value for c in ws[1]]
        for h in list(SHEETS.get(name, [])) + [k for row in rows for k in row]:
            if h not in header:
                header.append(h)
                ws.cell(1, len(header), h).font = Font(bold=True)
        for row in rows:
            ws.append([row.get(h, "") for h in header])


# =============================================================================
# Team results file (rebuilt from all participant files)
# =============================================================================
def participant_files(data_dir=None):
    """[(participant number, path)] of all participant workbooks, oldest session first."""
    data_dir = data_dir or config.DATA_DIR
    found = []
    for fname in os.listdir(data_dir) if os.path.isdir(data_dir) else []:
        m = PARTICIPANT_FILE_RE.match(fname) or OLD_PARTICIPANT_FILE_RE.match(fname)
        if m:
            found.append((m["stamp"], int(m["pid"]), os.path.join(data_dir, fname)))
    return [(pid, path) for _, pid, path in sorted(found)]


def existing_participants():
    """Participant numbers (as strings) that already have a workbook."""
    return {str(pid) for pid, _ in participant_files()}


def read_workbook_rows(path):
    """{sheet name: list of row dicts} from one participant workbook."""
    wb = load_workbook(path, read_only=True)
    try:
        data = {}
        for ws in wb:
            rows = ws.iter_rows(values_only=True)
            header = next(rows, None)
            if not header:
                continue
            data[ws.title] = [{h: ("" if v is None else v) for h, v in zip(header, row) if h is not None}
                              for row in rows if any(v is not None for v in row)]
        return data
    finally:
        wb.close()


def build_team_file(data_dir=None):
    """Rebuild the team results workbook from scratch out of ALL participant files.
    Returns (saved path, number of participant files, list of files that could not be read)."""
    data_dir = data_dir or config.DATA_DIR
    wb, n, skipped = new_workbook(), 0, []
    for _, path in participant_files(data_dir):
        try:
            data = read_workbook_rows(path)
        except Exception as e:           # damaged file / still being written by another session
            skipped.append(f"{os.path.basename(path)} ({e.__class__.__name__})")
            continue
        append_rows(wb, data)
        n += 1
    target = os.path.join(data_dir, config.TEAM_FILE)
    tmp = os.path.join(data_dir, f".{config.TEAM_FILE}.tmp")
    wb.save(tmp)
    try:
        os.replace(tmp, target)          # atomic: the team file is never left half-written
    except PermissionError:              # Windows: file is open in Excel
        stem = os.path.splitext(config.TEAM_FILE)[0]
        target = os.path.join(data_dir, f"{stem}_{datetime.now():%Y%m%d_%H%M%S}.xlsx")
        os.replace(tmp, target)
        print(f"WARNING: {config.TEAM_FILE} is open in another program. Saved to {target} instead "
              "(close the file and run: uv run merge-battery).")
    for s in skipped:
        print(f"WARNING: could not read {s} - it is not in the team file.")
    return target, n, skipped


# =============================================================================
# Test order (kept between sessions)
# =============================================================================
def load_order():
    """Saved test order -> (order, mode). Falls back to DEFAULT_ORDER if missing / invalid."""
    try:
        with open(os.path.join(config.DATA_DIR, config.ORDER_FILE), encoding="utf-8") as f:
            saved = json.load(f)
        order, mode = list(saved["order"]), str(saved.get("mode", "custom"))
        if sorted(order) == sorted(config.DEFAULT_ORDER):
            return order, mode
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return list(config.DEFAULT_ORDER), "default"


def save_order(order, mode):
    os.makedirs(config.DATA_DIR, exist_ok=True)
    with open(os.path.join(config.DATA_DIR, config.ORDER_FILE), "w", encoding="utf-8") as f:
        json.dump({"order": order, "mode": mode,
                   "changed": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}, f, indent=2)


# =============================================================================
# One session
# =============================================================================
class ResultsWriter:
    """Stores the trials of one participant and writes the participant workbook
    (after every trial) and the timing CSV (after every test)."""

    def __init__(self, participant, group, order, order_mode):
        self.participant, self.group = participant, group
        self.order, self.order_mode = order, order_mode
        self.tests = []            # CognitiveTest objects, give the Summary values
        self.current_pos = 0       # position of the running test in the order (1-based)
        self.finished = False
        self.timing = []           # (position, test, start, end, completed), to align with EEG
        self.data = {name: [] for name in SHEETS if name != "Summary"}
        now = datetime.now()
        self.session_start = now.strftime("%Y-%m-%d %H:%M")
        os.makedirs(config.DATA_DIR, exist_ok=True)
        stem = session_file_stem("battery", group, participant, now)
        self.path = os.path.join(config.DATA_DIR, stem + ".xlsx")
        self.timing_path = self.path[:-len(".xlsx")] + "_timing.csv"

    def record(self, sheet, trial, **values):
        """Store one trial and save the participant workbook straight away."""
        row = {"Participant": self.participant, "Group": self.group,
               "Test position (1-6)": self.current_pos, "Trial": trial}
        row.update(values)
        unknown = set(row) - set(SHEETS[sheet])
        if unknown:
            raise ValueError(f"Unknown column(s) for {sheet}: {unknown}")
        self.data[sheet].append(row)
        self.save()

    def summary_row(self):
        s = {"Participant": self.participant, "Group": self.group,
             "Date and time": self.session_start, "Test order": ", ".join(self.order),
             "Test order mode": self.order_mode,
             "Finished all tests": "yes" if self.finished else "no"}
        for test in self.tests:
            s.update(test.summary())
        return s

    def save(self):
        wb = new_workbook()
        append_rows(wb, {"Summary": [self.summary_row()], **self.data})
        wb.save(self.path)

    def log_test(self, position, name, start, end, completed):
        self.timing.append((position, name, start, end, completed))
        self.save_timing()

    def save_timing(self):
        """Position, start/end clock time of each test and the test order (to align with EEG)."""
        with open(self.timing_path, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["participant", "group", "order_mode", "test_order", "position", "test",
                        "start", "end", "duration_s", "completed"])
            order = " > ".join(self.order)
            for pos, name, start, end, completed in self.timing:
                w.writerow([self.participant, self.group, self.order_mode, order, pos, name,
                            f"{start:%H:%M:%S}", f"{end:%H:%M:%S}",
                            f"{(end - start).total_seconds():.0f}", int(completed)])
