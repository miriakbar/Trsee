"""Tests for the Trsee data format checker.

Run from the data-format folder:

    python3 -m unittest discover -s tests -v

Needs pyarrow. If the optional jsonschema package is installed, the schemas
and samples are also checked with it, as a second opinion.
"""

import glob
import json
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from trsee_format import check_capture, check_folder, check_results  # noqa: E402
from trsee_format.common import load_schema  # noqa: E402
from trsee_format.jsonschema_lite import SchemaError, Validator  # noqa: E402

SAMPLES = ROOT / "samples"
CAPTURE = SAMPLES / "capture"
RESULTS = SAMPLES / "results"


def messages(report, level=None):
    return [f"{f} > {w}: {m}" for lv, f, w, m in report.items if level in (None, lv)]


class SchemaFiles(unittest.TestCase):
    def test_every_schema_loads_and_uses_only_checked_keywords(self):
        for path in sorted(glob.glob(str(ROOT / "schemas/*/*.schema.json"))):
            name = Path(path).relative_to(ROOT / "schemas").as_posix()[:-len(".schema.json")]
            with self.subTest(schema=name):
                Validator(load_schema(name))

    def test_unknown_keyword_is_refused(self):
        with self.assertRaises(SchemaError):
            Validator({"type": "object", "minProperties": 1})

    def test_schemas_are_valid_json_schema(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema not installed (optional)")
        for path in sorted(glob.glob(str(ROOT / "schemas/*/*.schema.json"))):
            with self.subTest(schema=Path(path).name):
                with open(path, encoding="utf-8") as f:
                    jsonschema.Draft202012Validator.check_schema(json.load(f))


class SmallValidator(unittest.TestCase):
    schema = {
        "type": "object", "required": ["id", "n"], "additionalProperties": False,
        "properties": {
            "id": {"type": "string", "pattern": "^B[0-9]{2}$", "examples": ["B03"]},
            "n": {"type": "integer", "minimum": 0},
            "kind": {"enum": ["a", "b"]},
        },
    }

    def errs(self, data):
        return Validator(self.schema).errors(data)

    def test_good(self):
        self.assertEqual(self.errs({"id": "B03", "n": 2}), [])

    def test_plain_messages(self):
        found = dict(self.errs({"id": "Block3", "n": True, "kind": "c", "extra": 1}))
        self.assertEqual(found["id"], "should look like 'B03' (found 'Block3')")
        self.assertEqual(found["n"], "should be a whole number (found true)")
        self.assertIn("should be one of: a, b", found["kind"])
        self.assertIn("not a known field", found["extra"])

    def test_missing(self):
        self.assertIn(("n", "is missing"), self.errs({"id": "B03"}))

    def test_agrees_with_jsonschema_on_samples(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema not installed (optional)")
        pairs = [
            ("capture/manifest", CAPTURE / "quba-b03-valid/manifest.json"),
            ("capture/manifest", CAPTURE / "broken-bad-manifest/manifest.json"),
            ("capture/manifest", CAPTURE / "quba-b03-recovered-after-power-cut/manifest.json"),
            ("capture/manifest", CAPTURE / "broken-still-recording/manifest.json"),
            ("capture/rig_calibration", CAPTURE / "quba-b03-valid/rig_calibration.json"),
            ("results/run", RESULTS / "quba-b03-preharvest/run.json"),
            ("results/tree_map", RESULTS / "quba-b03-preharvest/tree_map.json"),
            ("results/block_summary", RESULTS / "quba-b03-preharvest/block_summary.json"),
            ("results/block_summary", RESULTS / "broken-totals/block_summary.json"),
        ]
        for name, path in pairs:
            with self.subTest(file=str(path.relative_to(SAMPLES))):
                schema = load_schema(name)
                data = json.loads(path.read_text(encoding="utf-8"))
                theirs = jsonschema.Draft202012Validator(
                    schema, format_checker=jsonschema.FormatChecker()).is_valid(data)
                ours = not Validator(schema).errors(data)
                self.assertEqual(ours, theirs)


class CaptureSamples(unittest.TestCase):
    def test_valid(self):
        r = check_capture(CAPTURE / "quba-b03-valid")
        self.assertTrue(r.ok, r.text())
        self.assertEqual(r.warnings, [], r.text())

    def test_no_wheel_sensor_is_fine(self):
        r = check_capture(CAPTURE / "quba-b03-no-wheel-sensor")
        self.assertTrue(r.ok, r.text())

    def test_recovered_after_power_cut_is_usable_with_a_warning(self):
        r = check_capture(CAPTURE / "quba-b03-recovered-after-power-cut")
        self.assertTrue(r.ok, r.text())
        self.assertTrue(any("cut short by a power cut" in m for m in messages(r, "WARN")))

    def expect(self, name, *snippets):
        r = check_capture(CAPTURE / name)
        self.assertFalse(r.ok, r.text())
        found = "\n".join(messages(r, "ERROR"))
        for s in snippets:
            self.assertIn(s, found, r.text())
        return r

    def test_bad_manifest(self):
        self.expect("broken-bad-manifest", "unit_serial: is missing",
                    "scan_kind: should be one of")

    def test_still_recording(self):
        r = self.expect("broken-still-recording", "this scan is not finished")
        self.assertTrue(any(".partial" in m for m in messages(r, "WARN")))

    def test_checksum(self):
        self.expect("broken-checksum", "segments/s002/right.svo2", "checksum does not match")

    def test_pose_time_backwards(self):
        self.expect("broken-pose-time", "gnss/pose/part-0001.parquet > row 102",
                    "times go backwards")

    def test_missing_video(self):
        self.expect("broken-missing-video", "segments/s003/right.svo2", "video file is missing")


class CaptureEdits(unittest.TestCase):
    """Small changes to the valid sample, made in a temporary copy."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.scan = self.tmp / "scan"
        shutil.copytree(CAPTURE / "quba-b03-valid", self.scan)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def edit(self, change):
        p = self.scan / "manifest.json"
        m = json.loads(p.read_text())
        change(m)
        p.write_text(json.dumps(m, indent=2))
        return check_capture(self.scan)

    def test_rows_seen_must_match_the_alley(self):
        def change(m):
            m["segments"][0]["rows_seen"]["left"] = "B03-R05"
        r = self.edit(change)
        self.assertTrue(any("lies between rows" in m for m in messages(r, "ERROR")), r.text())

    def test_one_camera_gives_a_warning(self):
        def change(m):
            m["cameras"] = [c for c in m["cameras"] if c["side"] == "left"]
            for s in m["segments"]:
                s["video"].pop("right")
        r = self.edit(change)
        self.assertTrue(any("cameras only on one side" in m for m in messages(r, "WARN")),
                        r.text())

    def test_faces_not_blurred_gives_a_warning(self):
        r = self.edit(lambda m: m["privacy"].update(faces_blurred=False))
        self.assertTrue(r.ok, r.text())
        self.assertTrue(any("faces are not blurred" in m for m in messages(r, "WARN")))

    def test_wheel_flag_without_data(self):
        shutil.rmtree(self.scan / "sensors/wheel")

        def change(m):
            for rel in list(m["files_sha256"]):
                if rel.startswith("sensors/wheel/"):
                    del m["files_sha256"][rel]
        r = self.edit(change)
        self.assertTrue(any("no wheel data found" in m for m in messages(r, "ERROR")), r.text())

    def test_leftover_partial_file_in_finished_scan(self):
        (self.scan / "segments/s001/left.svo2.partial").write_bytes(b"x")
        r = check_capture(self.scan)
        self.assertTrue(any("unfinished file left behind" in m for m in messages(r, "ERROR")))

    def test_damaged_parquet(self):
        (self.scan / "segments/s002/frames.parquet").write_bytes(b"PAR1 not really")
        r = check_capture(self.scan)
        self.assertTrue(any("cannot be read as a Parquet table" in m for m in messages(r, "ERROR")))


class ResultsSamples(unittest.TestCase):
    def test_valid(self):
        r = check_results(RESULTS / "quba-b03-preharvest")
        self.assertTrue(r.ok, r.text())
        self.assertEqual(r.warnings, [], r.text())

    def expect(self, name, *snippets):
        r = check_results(RESULTS / name)
        self.assertFalse(r.ok, r.text())
        found = "\n".join(messages(r, "ERROR"))
        for s in snippets:
            self.assertIn(s, found, r.text())

    def test_unknown_tree(self):
        self.expect("broken-unknown-tree", "B03-R15-T001", "not in the tree map")

    def test_totals(self):
        self.expect("broken-totals", "blocks[0].visible_fruit", "says 4920")

    def test_photos(self):
        self.expect("broken-photos", "faces must be blurred",
                    "photos/B03-R12-T001_west.jpg is missing")

    def test_check_folder_tells_the_two_apart(self):
        self.assertEqual(check_folder(RESULTS / "quba-b03-preharvest").kind, "results")
        self.assertEqual(check_folder(CAPTURE / "quba-b03-valid").kind, "capture")


class FullFarm(unittest.TestCase):
    def test_full_quba_results_check_quickly(self):
        import make_samples
        with tempfile.TemporaryDirectory() as tmp:
            folder = make_samples.make_results(
                Path(tmp), "full", rows=list(range(1, 25)), trees_per_row=50,
                blocks=("B01", "B02", "B03", "B04", "B05", "B06"), photos_for=(),
                seen=lambda r: ["west", "east"])
            start = time.time()
            r = check_results(folder)
            self.assertTrue(r.ok, r.text())
            self.assertLess(time.time() - start, 20)


class CommandLine(unittest.TestCase):
    def test_exit_codes_and_json(self):
        import subprocess
        good = subprocess.run([sys.executable, str(ROOT / "check.py"),
                               str(CAPTURE / "quba-b03-valid")], capture_output=True, text=True)
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        self.assertIn("Result: OK.", good.stdout)
        bad = subprocess.run([sys.executable, str(ROOT / "check.py"), "--json",
                              str(RESULTS / "broken-totals")], capture_output=True, text=True)
        self.assertEqual(bad.returncode, 1)
        out = json.loads(bad.stdout)
        self.assertFalse(out[0]["ok"])


if __name__ == "__main__":
    unittest.main()
