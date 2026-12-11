"""Shared pieces: loading schemas, collecting problems, reading tables."""

import hashlib
import json
import os
from pathlib import Path

from .jsonschema_lite import Validator

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas"
MAX_ROW_ERRORS = 5  # per table, so one bad column doesn't print 100,000 lines


def load_schema(name):
    """name like 'capture/manifest'."""
    with open(SCHEMA_DIR / f"{name}.schema.json", encoding="utf-8") as f:
        return json.load(f)


_validators = {}


def validator(name):
    if name not in _validators:
        _validators[name] = Validator(load_schema(name))
    return _validators[name]


class Report:
    """Collects problems. An error means the folder must not be used as is.
    A warning means it can be used, but someone should look."""

    def __init__(self, folder, kind):
        self.folder = Path(folder)
        self.kind = kind
        self.items = []  # (level, file, where, message)

    def error(self, file, message, where=""):
        self.items.append(("ERROR", file, where, message))

    def warn(self, file, message, where=""):
        self.items.append(("WARN", file, where, message))

    @property
    def errors(self):
        return [i for i in self.items if i[0] == "ERROR"]

    @property
    def warnings(self):
        return [i for i in self.items if i[0] == "WARN"]

    @property
    def ok(self):
        return not self.errors

    def schema_errors(self, file, schema_name, data, prefix=""):
        for where, msg in validator(schema_name).errors(data, prefix):
            self.error(file, msg, where)

    def text(self):
        what = {"capture": "scan folder", "results": "results folder"}[self.kind]
        lines = [f"Checking {what}: {self.folder}"]
        for level, file, where, msg in self.items:
            place = f"{file} > {where}" if where else file
            lines.append(f"  {level:<5}  {place}: {msg}")
        n_err, n_warn = len(self.errors), len(self.warnings)
        if n_err:
            lines.append(f"Result: NOT OK. {_count(n_err, 'problem')} to fix"
                         f"{', ' + _count(n_warn, 'warning') if n_warn else ''}.")
        elif n_warn:
            lines.append(f"Result: OK, with {_count(n_warn, 'warning')} to look at.")
        else:
            lines.append("Result: OK.")
        return "\n".join(lines)

    def as_dict(self):
        return {
            "folder": str(self.folder),
            "kind": self.kind,
            "ok": self.ok,
            "problems": [
                {"level": l, "file": f, "where": w, "message": m}
                for l, f, w, m in self.items
            ],
        }


def _count(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def read_json(report, folder, rel):
    """Read a JSON file, reporting a missing or broken file. Returns None then."""
    path = Path(folder) / rel
    if not path.is_file():
        report.error(rel, "file is missing")
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        report.error(rel, f"is not valid JSON (line {e.lineno}, column {e.colno}: {e.msg})")
    except UnicodeDecodeError:
        report.error(rel, "is not UTF-8 text")
    return None


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def all_files(folder):
    """Every file under folder, as paths relative to it with / separators."""
    folder = Path(folder)
    out = []
    for root, _dirs, files in os.walk(folder):
        for name in files:
            out.append((Path(root) / name).relative_to(folder).as_posix())
    return sorted(out)


# ---------------------------------------------------------------- tables

def _pyarrow():
    try:
        import pyarrow.parquet as pq  # noqa: F401
        return pq
    except ImportError:
        raise SystemExit(
            "This checker needs the pyarrow package to read .parquet files.\n"
            "Install it with:  python3 -m pip install pyarrow"
        )


_INT_TYPES = ("int8", "int16", "int32", "int64", "uint8", "uint16", "uint32", "uint64")


def read_table(report, folder, rels, schema_name, label=None):
    """Read one table made of one or more parquet files (read in the order given)
    and check every row against the row schema.

    Returns a list of row dicts, or None if the table could not be read.
    """
    pq = _pyarrow()
    schema = load_schema(schema_name)
    props = schema.get("properties", {})
    required = schema.get("required", [])
    label = label or rels[0]
    rows = []
    shown = 0
    hidden = 0
    for rel in rels:
        path = Path(folder) / rel
        try:
            table = pq.read_table(path)
        except Exception as e:  # pyarrow raises several kinds
            report.error(rel, f"cannot be read as a Parquet table ({type(e).__name__}). "
                              "It may be cut short or damaged.")
            return None
        names = table.column_names
        missing = [c for c in required if c not in names]
        for c in missing:
            report.error(rel, "column is missing", c)
        if missing:
            return None
        for c in names:
            if c not in props:
                report.warn(rel, "column is not in the format; it will be ignored", c)
        # Whole numbers must be stored as whole numbers (a float loses precision
        # on nanosecond times).
        for c, sub in props.items():
            if c in names and _wants_integer(sub):
                t = str(table.schema.field(c).type)
                if t not in _INT_TYPES and t != "null":
                    report.error(rel, f"column should hold whole numbers (int64), not {t}", c)
                    return None
        start = len(rows)
        for i, row in enumerate(table.to_pylist()):
            errs = validator(schema_name).errors(row)
            if errs:
                if shown < MAX_ROW_ERRORS:
                    for where, msg in errs[:3]:
                        report.error(rel, msg, f"row {i + 1}, {where}" if where else f"row {i + 1}")
                    shown += 1
                else:
                    hidden += 1
            row["_src"] = (rel, i + 1)
            rows.append(row)
        if len(rows) == start:
            report.warn(rel, "table has no rows")
    if hidden:
        report.error(label, f"... and {hidden} more rows with problems (not shown)")
    return rows


def _wants_integer(sub):
    t = sub.get("type")
    if t == "integer":
        return True
    return isinstance(t, list) and "integer" in t and "number" not in t


def show_ns(t):
    """Nanosecond Unix time as a readable UTC time, keeping milliseconds."""
    from datetime import datetime, timezone
    dt = datetime.fromtimestamp(t // 1_000_000_000, tz=timezone.utc)
    return f"{dt:%Y-%m-%d %H:%M:%S}.{(t % 1_000_000_000) // 1_000_000:03d} UTC"


def check_increasing(report, rel, rows, column="t_ns", key=None, unit="row"):
    """Times must go strictly forward (per key, e.g. per camera)."""
    last = {}
    for i, row in enumerate(rows):
        k = row.get(key) if key else None
        t = row.get(column)
        if not isinstance(t, int):
            continue
        if k in last and t <= last[k]:
            who = f" for {key} {k}" if key else ""
            src, n = row.get("_src", (rel, i + 1))
            report.error(src, f"times go backwards or repeat{who} "
                              f"({show_ns(t)} comes after {show_ns(last[k])})",
                         f"{unit} {n}, {column}")
            return False
        last[k] = t
    return True
