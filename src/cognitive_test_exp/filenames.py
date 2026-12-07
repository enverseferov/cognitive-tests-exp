"""File name convention shared by the test battery and the EEG recording.

    cognitive_<group>_<kind>_<YYYYMMDD>_<HHMMSS>_P<participant>
    e.g. cognitive_control_battery_20261203_101500_P6.xlsx
         cognitive_control_eeg_20261203_101430_P6.csv
"""

GROUPS = ("control", "experiment")


def session_file_stem(kind, group, participant, when):
    """kind = "battery" or "eeg", group = "control" / "experiment", when = datetime."""
    return f"cognitive_{group}_{kind}_{when:%Y%m%d_%H%M%S}_P{participant}"
