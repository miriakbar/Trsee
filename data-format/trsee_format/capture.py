"""Check a scan folder (capture bundle) from the Trsee unit. See capture-format.md."""

import json
import re
from datetime import datetime
from pathlib import Path

from .common import (Report, all_files, check_increasing, read_json, read_table,
                     sha256_of, validator)

TOLERANCE_NS = 2_000_000_000          # 2 s of slack on time windows
POSE_GAP_NS = 2_000_000_000           # a gap in positions longer than this is worth a warning
LOW_FRAME_SHARE = 0.9                 # fewer frames than this share of fps x time: warning
SENSOR_FOLDERS = {
    "pose": ("gnss/pose", "capture/pose", None),
    "wheel": ("sensors/wheel", "capture/wheel", "wheel"),
    "imu": ("sensors/imu", "capture/imu", "imu"),
}
PART_RE = re.compile(r"^part-[0-9]{4}\.parquet$")


def to_ns(stamp):
    dt = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return int(dt.timestamp()) * 1_000_000_000 + dt.microsecond * 1000


def check_capture(folder):
    folder = Path(folder)
    r = Report(folder, "capture")
    if not folder.is_dir():
        r.error(str(folder), "folder not found")
        return r

    m = read_json(r, folder, "manifest.json")
    if m is None:
        return r
    r.schema_errors("manifest.json", "capture/manifest", m)
    if r.errors:
        # The rest leans on the manifest being right; stop here to keep the list short.
        return r

    status = m["status"]
    if status == "recording":
        r.error("manifest.json", "this scan is not finished: the unit is still recording, or the "
                "power went before End and the unit has not tidied up yet. Restart the unit "
                "and let it recover the scan before using it.", "status")

    files = all_files(folder)
    _check_partials(r, files, status)
    window = _time_window(r, m)
    _check_calibration(r, folder, m)
    _check_events(r, folder, m)
    _check_sensors(r, folder, m, files, window)
    _check_segments(r, folder, m, window)
    _check_hashes(r, folder, m, files)
    _check_notes(r, m)
    return r


def _check_partials(r, files, status):
    partial = [f for f in files if f.endswith(".partial")]
    for f in partial:
        if status == "recording":
            r.warn(f, "file is still being written")
        else:
            r.error(f, "unfinished file left behind: a finished scan must not have .partial files")


def _time_window(r, m):
    start = to_ns(m["started_at"])
    if m["ended_at"] is None:
        return start, None
    end = to_ns(m["ended_at"])
    if end < start:
        r.error("manifest.json", "ended_at is before started_at", "ended_at")
    if m["status"] == "recovered":
        rec = m["recovery"]
        if rec["last_data_at"] != m["ended_at"]:
            r.error("manifest.json", "for a recovered scan, ended_at should equal "
                    "recovery.last_data_at", "ended_at")
        if to_ns(rec["recovered_at"]) < end:
            r.error("manifest.json", "recovered_at is before the scan ended", "recovery.recovered_at")
    return start, end


def _in_window(t, window):
    start, end = window
    if t < start - TOLERANCE_NS:
        return False
    return end is None or t <= end + TOLERANCE_NS


def _check_calibration(r, folder, m):
    cal = read_json(r, folder, "rig_calibration.json")
    if cal is None:
        return
    r.schema_errors("rig_calibration.json", "capture/rig_calibration", cal)
    if not isinstance(cal, dict) or not isinstance(cal.get("cameras"), list):
        return
    if cal.get("unit_serial") not in (None, m["unit_serial"]):
        r.error("rig_calibration.json", f"is for unit {cal.get('unit_serial')}, "
                f"but the scan was made by {m['unit_serial']}", "unit_serial")
    calibrated = {c.get("camera_id") for c in cal["cameras"] if isinstance(c, dict)}
    for cam in m["cameras"]:
        if cam["camera_id"] not in calibrated:
            r.error("rig_calibration.json", f"has no calibration for camera '{cam['camera_id']}'",
                    "cameras")
    res = cal.get("check_residual_m")
    if res is None:
        r.warn("rig_calibration.json", "the drive-both-ways self-test has not been run",
               "check_residual_m")
    elif isinstance(res, (int, float)) and res > 0.10:
        r.warn("rig_calibration.json", f"self-test result {res} m is over the 0.10 m limit: "
               "a camera or the antenna may have moved", "check_residual_m")


def _check_events(r, folder, m):
    rel = "events.jsonl"
    path = folder / rel
    if not path.is_file():
        r.error(rel, "file is missing")
        return
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    events = []
    line_nos = []
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            last = i == len(lines) - 1
            if last and m["status"] == "recording":
                r.warn(rel, "last line is cut short (expected after a power cut); it is ignored",
                       f"line {i + 1}")
            else:
                r.error(rel, "line is not valid JSON", f"line {i + 1}")
            continue
        for where, msg in validator("capture/events").errors(ev):
            r.error(rel, msg, f"line {i + 1}" + (f", {where}" if where else ""))
        events.append(ev)
        line_nos.append(i + 1)
    if not events:
        r.error(rel, "has no events")
        return
    times = [{"t_ns": e.get("t_ns"), "line": n} for e, n in zip(events, line_nos)]
    for a, b in zip(times, times[1:]):
        if isinstance(a["t_ns"], int) and isinstance(b["t_ns"], int) and b["t_ns"] < a["t_ns"]:
            r.error(rel, "events should be in time order; this one is earlier than the line "
                    "before it", f"line {b['line']}, t_ns")
            break
    types = [e.get("type") for e in events]
    if types[0] != "start":
        r.error(rel, "the first event should be 'start'", "line 1")
    if m["status"] == "complete" and "end" not in types:
        r.error(rel, "a complete scan should have an 'end' event")
    if m["status"] == "recovered" and "recovery" not in types:
        r.error(rel, "a recovered scan should have a 'recovery' event")


def _parts(r, files, folder_rel, required, name):
    parts = sorted(f for f in files if f.startswith(folder_rel + "/") and f.endswith(".parquet"))
    bad = [p for p in parts if not PART_RE.match(p.rsplit("/", 1)[1])]
    for p in bad:
        r.error(p, "file name should be part-0001.parquet, part-0002.parquet and so on")
    parts = [p for p in parts if p not in bad]
    if not parts and required:
        r.error(folder_rel + "/", f"no {name} data found (expected part-0001.parquet and so on)")
    return parts


def _check_sensors(r, folder, m, files, window):
    for name, (folder_rel, schema, flag) in SENSOR_FOLDERS.items():
        wanted = True if flag is None else m["sensors"][flag]
        parts = _parts(r, files, folder_rel, wanted, name)
        if not parts:
            continue
        if not wanted:
            r.warn(folder_rel + "/", f"{name} data is here, but the manifest says "
                   f"sensors.{flag} is false; it will be ignored")
            continue
        rows = read_table(r, folder, parts, schema, label=folder_rel + "/")
        if not rows:
            continue
        if not check_increasing(r, folder_rel + "/", rows):
            continue
        times = [row["t_ns"] for row in rows if isinstance(row.get("t_ns"), int)]
        outside = [t for t in times if not _in_window(t, window)]
        if outside:
            r.error(folder_rel + "/", f"{len(outside)} readings fall outside the scan's start "
                    "and end times (clock problem?)")
        if name == "pose":
            _check_pose(r, folder_rel, rows, times, m, window)

    if m["gnss"]["raw_log"] and "gnss/raw.ubx" not in files:
        r.error("gnss/raw.ubx", "file is missing, but the manifest says raw GNSS was logged")
    if not m["gnss"]["raw_log"]:
        r.warn("manifest.json", "raw GNSS was not logged, so positions cannot be corrected "
               "afterwards (PPK)", "gnss.raw_log")


def _check_pose(r, folder_rel, rows, times, m, window):
    gaps = [(a, b) for a, b in zip(times, times[1:]) if b - a > POSE_GAP_NS]
    if gaps:
        longest = max(b - a for a, b in gaps) / 1e9
        r.warn(folder_rel + "/", f"{len(gaps)} gaps in positions longer than "
               f"{POSE_GAP_NS / 1e9:.0f} s (longest {longest:.1f} s)")
    for seg in m["segments"]:
        inside = [t for t in times if seg["t_start_ns"] <= t <= seg["t_end_ns"]]
        if not inside:
            r.error(folder_rel + "/", f"no positions during segment {seg['segment_id']}")
    if times and window[1] is not None and m["status"] == "complete":
        if times[0] > window[0] + 60 * 1_000_000_000:
            r.warn(folder_rel + "/", "positions start more than a minute after Start")


def _check_segments(r, folder, m, window):
    cams = {c["camera_id"]: c for c in m["cameras"]}
    sides = {c["side"] for c in m["cameras"]}
    if sides != {"left", "right"}:
        r.warn("manifest.json", "cameras only on one side: with one camera and up-and-down "
               "driving, every other row is missed", "cameras")
    if len(cams) != len(m["cameras"]):
        r.error("manifest.json", "two cameras have the same camera_id", "cameras")

    segs = m["segments"]
    if not segs and m["status"] != "recording":
        r.error("manifest.json", "a finished scan should have at least one segment", "segments")
    ids = [s["segment_id"] for s in segs]
    if len(set(ids)) != len(ids):
        r.error("manifest.json", "segment_id values repeat", "segments")

    prev_end = None
    for i, seg in enumerate(segs):
        where = f"segments[{i}]"
        sid = seg["segment_id"]
        if seg["t_end_ns"] <= seg["t_start_ns"]:
            r.error("manifest.json", "segment ends before it starts", where)
        if prev_end is not None and seg["t_start_ns"] < prev_end:
            r.error("manifest.json", "segment overlaps the one before it (segments must be in "
                    "time order)", where)
        prev_end = seg["t_end_ns"]
        if not (_in_window(seg["t_start_ns"], window) and _in_window(seg["t_end_ns"], window)):
            r.error("manifest.json", "segment times fall outside the scan's start and end", where)
        if not seg["complete"]:
            is_last = i == len(segs) - 1
            if m["status"] != "recovered" or not is_last:
                r.error("manifest.json", "only the last segment of a recovered scan can be "
                        "incomplete", f"{where}.complete")
            elif m["recovery"]["partial_segment_id"] != sid:
                r.error("manifest.json", f"recovery.partial_segment_id should be '{sid}'",
                        "recovery.partial_segment_id")
            else:
                r.warn("manifest.json", f"segment {sid} was cut short by a power cut; the "
                       "analysis uses what was saved", where)
        _check_alley(r, m, seg, where)
        _check_segment_files(r, folder, seg, cams, where)

    if m["status"] == "recovered" and m["recovery"]["partial_segment_id"] not in (None, *ids):
        r.error("manifest.json", "recovery.partial_segment_id names a segment that is not in "
                "the list", "recovery.partial_segment_id")


def _check_alley(r, m, seg, where):
    alley = seg["alley"]
    seen = [v for v in seg["rows_seen"].values() if v is not None]
    for row in seen:
        if row[:3] not in m["block_ids"]:
            r.error("manifest.json", f"row {row} is not in the scan's blocks "
                    f"({', '.join(m['block_ids'])})", f"{where}.rows_seen")
    if alley is None:
        return
    block, a = alley[:3], int(alley[5:])
    if block not in m["block_ids"]:
        r.error("manifest.json", f"alley {alley} is not in the scan's blocks", f"{where}.alley")
    expected = {f"{block}-R{a:02d}", f"{block}-R{a + 1:02d}"}
    if not set(seen) <= expected:
        r.error("manifest.json", f"alley {alley} lies between rows "
                f"{' and '.join(sorted(expected))}, but rows_seen says {', '.join(seen)}",
                f"{where}.rows_seen")
    if len(seen) == 2 and seen[0] == seen[1]:
        r.error("manifest.json", "both sides see the same row", f"{where}.rows_seen")


def _check_segment_files(r, folder, seg, cams, where):
    sid = seg["segment_id"]
    video = seg["video"]
    if not video:
        r.error("manifest.json", "segment lists no video", f"{where}.video")
    for cam_id in cams:
        if cam_id not in video:
            r.error("manifest.json", f"no video from camera '{cam_id}' in segment {sid}",
                    f"{where}.video")
    for cam_id, rel in video.items():
        if cam_id not in cams:
            r.error("manifest.json", f"camera '{cam_id}' is not in the cameras list",
                    f"{where}.video")
        if not rel.startswith(f"segments/{sid}/"):
            r.error("manifest.json", f"file should be inside segments/{sid}/", f"{where}.video")
        path = folder / rel
        if not path.is_file():
            r.error(rel, "video file is missing")
        elif path.stat().st_size == 0:
            r.error(rel, "video file is empty")

    rel = seg["frames_file"]
    if not rel.startswith(f"segments/{sid}/"):
        r.error("manifest.json", f"file should be inside segments/{sid}/", f"{where}.frames_file")
    if not (folder / rel).is_file():
        r.error(rel, "frame index is missing")
        return
    rows = read_table(r, folder, [rel], "capture/frames")
    if not rows:
        return
    check_increasing(r, rel, rows, key="camera_id")
    by_cam = {}
    for row in rows:
        by_cam.setdefault(row.get("camera_id"), []).append(row)
    for cam_id in video:
        if cam_id not in by_cam:
            r.error(rel, f"no frames listed for camera '{cam_id}'")
    for cam_id, cam_rows in by_cam.items():
        if cam_id not in video:
            r.error(rel, f"frames listed for camera '{cam_id}', which has no video in this segment")
            continue
        ts = [x["t_ns"] for x in cam_rows if isinstance(x.get("t_ns"), int)]
        if ts and (ts[0] < seg["t_start_ns"] - TOLERANCE_NS or ts[-1] > seg["t_end_ns"] + TOLERANCE_NS):
            r.error(rel, f"frames for camera '{cam_id}' fall outside the segment's start and end")
        nums = [x["frame_no"] for x in cam_rows if isinstance(x.get("frame_no"), int)]
        if nums != sorted(set(nums)):
            r.error(rel, f"frame numbers for camera '{cam_id}' repeat or go backwards")
        fps = cams.get(cam_id, {}).get("fps")
        secs = (seg["t_end_ns"] - seg["t_start_ns"]) / 1e9
        if fps and secs > 1 and seg["complete"]:
            expected = fps * secs
            if len(cam_rows) < LOW_FRAME_SHARE * expected:
                r.warn(rel, f"camera '{cam_id}' has {len(cam_rows)} frames; about "
                       f"{expected:.0f} expected at {fps:g} fps (frames dropped?)")


def _check_hashes(r, folder, m, files):
    listed = m["files_sha256"]
    for rel, digest in listed.items():
        path = folder / rel
        if not path.is_file():
            r.error(rel, "is listed in files_sha256 but is missing")
        elif sha256_of(path) != digest:
            r.error(rel, "checksum does not match files_sha256: the file changed or is damaged")
    if m["status"] == "recording":
        return
    needed = set()
    for seg in m["segments"]:
        needed.update(seg["video"].values())
        needed.add(seg["frames_file"])
    for rel in files:
        if rel == "manifest.json" or rel.endswith(".partial"):
            continue
        if rel in needed and rel not in listed:
            r.error(rel, "has no checksum in files_sha256, so its upload cannot be checked")
        elif rel not in listed:
            r.warn(rel, "has no checksum in files_sha256, so it will not be uploaded")


def _check_notes(r, m):
    if not m["privacy"]["faces_blurred"]:
        r.warn("manifest.json", "faces are not blurred yet; they must be blurred before the "
               "video is uploaded", "privacy.faces_blurred")
    off = m["time_sync"]["max_offset_ms"]
    if m["time_sync"]["source"] == "none" or (off is not None and off > 5):
        r.warn("manifest.json", "camera and GNSS clocks may be more than 5 ms apart, which "
               "shifts positions along the row", "time_sync")
    if m["scan_kind"] != "mapping" and m["tree_map_version"] is None:
        r.error("manifest.json", "a counting scan needs the tree map version it used",
                "tree_map_version")
    share = m["gnss"].get("fix_share")
    if share and m["status"] != "recording":
        total = share["fixed"] + share["float"] + share["none"]
        if abs(total - 1) > 0.02:
            r.error("manifest.json", f"fix shares should add up to 1 (they add up to {total:.2f})",
                    "gnss.fix_share")
