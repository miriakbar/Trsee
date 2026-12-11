#!/usr/bin/env python3
"""Check Trsee scan folders and results folders against the data format.

    python3 check.py PATH [PATH ...]
    python3 check.py --json PATH

PATH is a scan folder (it has manifest.json) or a results folder (it has
run.json). Prints every problem in plain words. Exits with 0 when every
folder is OK (warnings allowed), 1 when any folder has a problem to fix,
and 2 when it was called wrongly.

Needs Python 3.9 or later and the pyarrow package (python3 -m pip install pyarrow).
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from trsee_format import check_folder  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check Trsee scan folders and results folders against the data format.")
    parser.add_argument("paths", nargs="+", help="scan folder or results folder")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)

    reports = [check_folder(p) for p in args.paths]
    if args.json:
        print(json.dumps([r.as_dict() for r in reports], indent=2, ensure_ascii=False))
    else:
        print("\n\n".join(r.text() for r in reports))
    return 0 if all(r.ok for r in reports) else 1


if __name__ == "__main__":
    sys.exit(main())
