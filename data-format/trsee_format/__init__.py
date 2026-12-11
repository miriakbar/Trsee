"""Trsee data formats: checks for scan folders and results folders."""

from .capture import check_capture
from .results import check_results

__all__ = ["check_capture", "check_results", "check_folder"]


def check_folder(folder):
    """Check a scan folder or a results folder, whichever it is."""
    from pathlib import Path
    folder = Path(folder)
    if (folder / "run.json").is_file():
        return check_results(folder)
    return check_capture(folder)
