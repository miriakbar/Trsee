#!/usr/bin/env python3
"""Rebuild the sample folders in ../samples.

    python3 tools/make_samples.py            # writes data-format/samples/
    python3 tools/make_samples.py --out DIR  # writes somewhere else

The samples are made-up Quba Orchard data, cut down to stay small:
block B03, rows 11 to 14, 12 trees per row (the real rows hold about 50),
and a 70-second scan of three alleys. Video files are short placeholders,
not real video. Photos are a tiny blank JPEG.

Each "broken-..." sample has one kind of fault, used by tests/test_check.py.
"""

import argparse
import hashlib
import json
import math
import shutil
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
NS = uuid.UUID("1b671a64-40d5-491e-99b0-da01ff1f3341")  # fixed, so IDs are the same every run

# --- Quba Orchard geometry (sample data, as in the prototypes) --------------
FARM_ID = "quba-orchard"
ORIGIN_LAT, ORIGIN_LON = 41.3605, 48.5115   # south-west corner of block B03 (sample)
ROW_SPACING, TREE_SPACING = 4.2, 1.6
SAMPLE_ROWS = [11, 12, 13, 14]
TREES_PER_ROW = 12
START = datetime(2027, 10, 4, 7, 12, 3, tzinfo=timezone.utc)
SPEED = 1.4
FPS = 15
TINY_JPEG = bytes.fromhex(
    "ffd8ffe000104a46494600010100000100010000ffdb004300080606070605080707070909080a0c140d0c"
    "0b0b0c1912130f141d1a1f1e1d1a1c1c20242e2720222c231c1c2837292c30313434341f27393d38323c2e"
    "333432ffc0000b080001000101011100ffc4001f0000010501010101010100000000000000000102030405"
    "060708090a0bffc400b5100002010303020403050504040000017d01020300041105122131410613516107"
    "227114328191a1082342b1c11552d1f02433627282090a161718191a25262728292a3435363738393a4344"
    "45464748494a535455565758595a636465666768696a737475767778797a838485868788898a9293949596"
    "9798999aa2a3a4a5a6a7a8a9aab2b3b4b5b6b7b8b9bac2c3c4c5c6c7c8c9cad2d3d4d5d6d7d8d9dae1e2e3"
    "e4e5e6e7e8e9eaf1f2f3f4f5f6f7f8f9faffda0008010100003f00fbfcffd9"
)


def uid(name):
    return str(uuid.uuid5(NS, name))


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def ns(dt):
    return int(dt.timestamp()) * 1_000_000_000


# --- coordinates --------------------------------------------------------------

def local_to_latlon(x, y):
    """x metres east, y metres north of the block origin."""
    lat = ORIGIN_LAT + y / 111_132.0
    lon = ORIGIN_LON + x / (111_320.0 * math.cos(math.radians(ORIGIN_LAT)))
    return lat, lon


def utm39n(lat, lon):
    """WGS84 latitude/longitude to UTM zone 39N easting/northing (metres)."""
    a, f, k0 = 6378137.0, 1 / 298.257223563, 0.9996
    e2 = f * (2 - f)
    ep2 = e2 / (1 - e2)
    lat_r, lon_r = math.radians(lat), math.radians(lon)
    lon0 = math.radians(51.0)  # zone 39 central meridian
    n = a / math.sqrt(1 - e2 * math.sin(lat_r) ** 2)
    t = math.tan(lat_r) ** 2
    c = ep2 * math.cos(lat_r) ** 2
    aa = math.cos(lat_r) * (lon_r - lon0)
    m = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * lat_r
             - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * math.sin(2 * lat_r)
             + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * math.sin(4 * lat_r)
             - (35 * e2 ** 3 / 3072) * math.sin(6 * lat_r))
    east = k0 * n * (aa + (1 - t + c) * aa ** 3 / 6
                     + (5 - 18 * t + t * t + 72 * c - 58 * ep2) * aa ** 5 / 120) + 500000.0
    north = k0 * (m + n * math.tan(lat_r) * (aa ** 2 / 2 + (5 - t + 9 * c + 4 * c * c) * aa ** 4 / 24
                                              + (61 - 58 * t + t * t + 600 * c - 330 * ep2) * aa ** 6 / 720))
    return round(east, 3), round(north, 3)


def row_x(row):
    return (row - 1) * ROW_SPACING


def tree_y(index):
    return (index - 1) * TREE_SPACING + 1.0


# --- files --------------------------------------------------------------------

def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_table(path, columns, types):
    path.parent.mkdir(parents=True, exist_ok=True)
    arrays = {k: pa.array(v, type=types[k]) for k, v in columns.items()}
    pq.write_table(pa.table(arrays), path, compression="zstd")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --- capture sample -----------------------------------------------------------

def plan_drive():
    """Three alley passes with turns between them. Returns segments and a
    function giving (x, y, heading, speed) at a time in seconds after Start."""
    length = (TREES_PER_ROW - 1) * TREE_SPACING + 4.0  # pass runs 1 m past each end
    seg_secs = length / SPEED
    passes = [  # alley number, direction
        (11, "N"), (12, "S"), (13, "N"),
    ]
    segs, t = [], 5.0
    for a, d in passes:
        segs.append({"alley": a, "dir": d, "t0": t, "t1": t + seg_secs})
        t += seg_secs + 8.0
    total = segs[-1]["t1"] + 5.0

    def where(ts):
        for i, s in enumerate(segs):
            x = (s["alley"] - 0.5) * ROW_SPACING
            if s["t0"] <= ts <= s["t1"]:
                d = (ts - s["t0"]) * SPEED
                y = -1.0 + d if s["dir"] == "N" else length - 1.0 - d
                return x, y, 0.0 if s["dir"] == "N" else 180.0, SPEED
            nxt = segs[i + 1] if i + 1 < len(segs) else None
            if nxt and s["t1"] < ts < nxt["t0"]:  # headland turn, a half circle
                frac = (ts - s["t1"]) / (nxt["t0"] - s["t1"])
                y_end = length - 1.0 if s["dir"] == "N" else -1.0
                cx = x + ROW_SPACING / 2
                ang = math.pi * frac
                sign = 1 if s["dir"] == "N" else -1
                px = cx - ROW_SPACING / 2 * math.cos(ang)
                py = y_end + sign * ROW_SPACING / 2 * math.sin(ang)
                if s["dir"] == "N":
                    heading = (0.0 + 180.0 * frac) % 360
                else:
                    heading = (180.0 - 180.0 * frac) % 360
                return px, py, heading, 0.9
        first, last = segs[0], segs[-1]
        if ts < first["t0"]:
            return (first["alley"] - 0.5) * ROW_SPACING, -1.0, 0.0, 0.0
        lx = (last["alley"] - 0.5) * ROW_SPACING
        return lx, length - 1.0 if last["dir"] == "N" else -1.0, 0.0, 0.0

    return segs, total, where


def make_capture(out, name, *, wheel=True, recovered=False):
    scan_id = uid(f"scan-{name}")
    folder = out / name
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    segs, total, where = plan_drive()
    t0 = START
    cut_at = None
    if recovered:  # power goes 6 s into the third pass
        cut_at = segs[2]["t0"] + 6.0
        segs[2]["t1"] = cut_at
        total = cut_at

    def tns(sec):
        return ns(t0) + int(round(sec * 1e9))

    # sensors, written as parts of up to 60 s
    def sensor(folder_rel, hz, make_row, types):
        n = int(total * hz) + 1
        rows = [make_row(i / hz) for i in range(n)]
        part_len = 60 * hz
        for p in range(0, len(rows), part_len):
            chunk = rows[p:p + part_len]
            cols = {k: [r[k] for r in chunk] for k in types}
            write_table(folder / folder_rel / f"part-{p // part_len + 1:04d}.parquet", cols, types)

    def pose_row(s):
        x, y, hd, sp = where(s)
        lat, lon = local_to_latlon(x, y)
        e, n = utm39n(lat, lon)
        return {"t_ns": tns(s), "lat": round(lat, 8), "lon": round(lon, 8), "alt_m": 612.4,
                "easting_m": e, "northing_m": n, "heading_deg": round(hd, 2), "speed_mps": sp,
                "fix_type": "rtk_fixed", "h_acc_m": 0.02, "source": "rtk"}

    sensor("gnss/pose", 20, pose_row, {
        "t_ns": pa.int64(), "lat": pa.float64(), "lon": pa.float64(), "alt_m": pa.float64(),
        "easting_m": pa.float64(), "northing_m": pa.float64(), "heading_deg": pa.float64(),
        "speed_mps": pa.float64(), "fix_type": pa.string(), "h_acc_m": pa.float64(),
        "source": pa.string()})
    if wheel:
        def wheel_row(s):
            _, _, _, sp = where(s)
            return {"t_ns": tns(s), "ticks": int(s * SPEED * 40), "speed_mps": sp}
        sensor("sensors/wheel", 10, wheel_row,
               {"t_ns": pa.int64(), "ticks": pa.int64(), "speed_mps": pa.float64()})

    def imu_row(s):
        return {"t_ns": tns(s), "ax": 0.02, "ay": -0.01, "az": 9.81, "gx": 0.0, "gy": 0.0, "gz": 0.001}
    sensor("sensors/imu", 50, imu_row, {k: (pa.int64() if k == "t_ns" else pa.float64())
                                        for k in ["t_ns", "ax", "ay", "az", "gx", "gy", "gz"]})
    (folder / "gnss").mkdir(exist_ok=True)
    (folder / "gnss/raw.ubx").write_bytes(b"\xb5\x62" + b"SAMPLE raw GNSS log placeholder\n")

    # segments
    segments, events = [], [{"t_ns": tns(0), "type": "start"}]
    for i, s in enumerate(segs):
        sid = f"s{i + 1:03d}"
        a = s["alley"]
        left_row, right_row = (a, a + 1) if s["dir"] == "N" else (a + 1, a)
        video = {}
        for cam in ("left", "right"):
            rel = f"segments/{sid}/{cam}.svo2"
            (folder / rel).parent.mkdir(parents=True, exist_ok=True)
            (folder / rel).write_bytes(f"SAMPLE placeholder for {cam} camera video, {sid}\n".encode())
            video[cam] = rel
        n = int((s["t1"] - s["t0"]) * FPS)
        cols = {"t_ns": [], "camera_id": [], "frame_no": [], "exposure_us": [], "gain_db": []}
        for cam in ("left", "right"):
            for k in range(n):
                cols["t_ns"].append(tns(s["t0"] + k / FPS) + (0 if cam == "left" else 200_000))
                cols["camera_id"].append(cam)
                cols["frame_no"].append(k)
                cols["exposure_us"].append(800.0)
                cols["gain_db"].append(3.0)
        write_table(folder / f"segments/{sid}/frames.parquet", cols, {
            "t_ns": pa.int64(), "camera_id": pa.string(), "frame_no": pa.int64(),
            "exposure_us": pa.float64(), "gain_db": pa.float64()})
        complete = not (recovered and i == len(segs) - 1)
        segments.append({
            "segment_id": sid, "alley": f"B03-A{a:02d}",
            "rows_seen": {"left": f"B03-R{left_row:02d}", "right": f"B03-R{right_row:02d}"},
            "direction": s["dir"], "t_start_ns": tns(s["t0"]), "t_end_ns": tns(s["t1"]),
            "complete": complete, "mean_speed_mps": SPEED, "dropped_frames": 0,
            "video": video, "frames_file": f"segments/{sid}/frames.parquet"})
        events.append({"t_ns": tns(s["t0"]), "type": "segment_start", "segment_id": sid})
        if complete:
            events.append({"t_ns": tns(s["t1"]), "type": "segment_end", "segment_id": sid})
        if i == 1:
            events.append({"t_ns": tns(s["t0"] + 3.0), "type": "warning", "code": "gps_weak",
                           "message": "RTK float for 2 s"})

    ended = t0 + timedelta(seconds=total)
    if not recovered:
        events.append({"t_ns": tns(total), "type": "end", "message": "driver pressed End"})
    events.sort(key=lambda e: e["t_ns"])
    lines = [json.dumps(e) for e in events]
    if recovered:
        recovered_at = ended + timedelta(minutes=4)
        lines.append(json.dumps({"t_ns": ns(recovered_at), "type": "recovery",
                                 "message": "power returned; segment s003 kept as cut short"}))
    text = "\n".join(lines) + "\n"
    (folder / "events.jsonl").write_text(text, encoding="utf-8")

    write_json(folder / "rig_calibration.json", {
        "schema_version": "rig_calibration/1.0", "calibration_id": "cal-20270301-01",
        "unit_serial": "TRS-U001", "created_at": "2027-03-01T09:30:00Z",
        "antenna": {"model": "ArduSimple multi-band", "position": "cab_roof_centre"},
        "cameras": [
            {"camera_id": "left", "intrinsics_source": "factory", "x_m": 3.4, "y_m": 0.3,
             "z_m": -1.55, "roll_deg": 90.0, "pitch_deg": 12.0, "yaw_deg": 90.0},
            {"camera_id": "right", "intrinsics_source": "factory", "x_m": 3.4, "y_m": -0.3,
             "z_m": -1.55, "roll_deg": -90.0, "pitch_deg": 12.0, "yaw_deg": -90.0}],
        "check_residual_m": 0.06})

    files = {}
    for path in sorted(folder.rglob("*")):
        if path.is_file():
            files[path.relative_to(folder).as_posix()] = sha256(path)

    manifest = {
        "schema_version": "capture/1.0", "scan_id": scan_id,
        "status": "recovered" if recovered else "complete",
        "unit_serial": "TRS-U001", "sw_version": "0.3.2", "farm_id": FARM_ID,
        "block_ids": ["B03"], "tree_map_version": 1, "scan_kind": "preharvest",
        "operator_id": "driver-01", "started_at": iso(t0), "ended_at": iso(ended),
        "end_reason": "power_loss" if recovered else "driver",
        "time_sync": {"source": "gnss_pps", "max_offset_ms": 1.8},
        "cameras": [
            {"camera_id": cam, "side": cam, "model": "ZED X", "serial": f"ZX-00{k + 1}",
             "resolution": "1920x1200", "fps": FPS, "codec": "h265",
             "orientation": "portrait", "height_m": 1.3}
            for k, cam in enumerate(("left", "right"))],
        "gnss": {"receiver": "ZED-F9R", "corrections": "ntrip:AzPOS", "raw_log": True,
                 "fix_share": {"fixed": 0.95, "float": 0.05, "none": 0.0}},
        "sensors": {"wheel": wheel, "imu": True},
        "privacy": {"faces_blurred": True, "method": "on-unit face detector, Gaussian blur"},
        "segments": segments,
        "files_sha256": files,
    }
    if recovered:
        manifest["recovery"] = {
            "recovered_at": iso(recovered_at), "last_data_at": iso(ended),
            "partial_segment_id": "s003",
            "note": "Ignition off during s003. Video and frame index kept up to the cut."}
    write_json(folder / "manifest.json", manifest)
    return folder


def rehash(folder):
    m = json.loads((folder / "manifest.json").read_text())
    for rel in m["files_sha256"]:
        if (folder / rel).is_file():
            m["files_sha256"][rel] = sha256(folder / rel)
    write_json(folder / "manifest.json", m)


def edit_manifest(folder, change):
    m = json.loads((folder / "manifest.json").read_text())
    change(m)
    write_json(folder / "manifest.json", m)


def make_broken_captures(out, valid):
    # 1. manifest with a wrong scan kind and no unit serial
    f = out / "broken-bad-manifest"
    shutil.copytree(valid, f, dirs_exist_ok=False)
    edit_manifest(f, lambda m: (m.update(scan_kind="harvest"), m.pop("unit_serial")))

    # 2. engine stopped during the third pass and the unit never recovered the scan
    f = out / "broken-still-recording"
    shutil.copytree(valid, f)
    for cam in ("left", "right"):
        (f / f"segments/s003/{cam}.svo2").rename(f / f"segments/s003/{cam}.svo2.partial")
    (f / "segments/s003/frames.parquet").unlink()

    def still_recording(m):
        last = m["segments"].pop()
        for rel in [*last["video"].values(), last["frames_file"], "events.jsonl",
                    "gnss/raw.ubx"]:
            m["files_sha256"].pop(rel, None)
        m.update(status="recording", ended_at=None, end_reason=None)
        m["gnss"].pop("fix_share")
    edit_manifest(f, still_recording)
    ev = (f / "events.jsonl").read_text().splitlines()
    (f / "events.jsonl").write_text("\n".join(e for e in ev if '"end"' not in e and "s003" not in e) + "\n")

    # 3. a video file changed after its checksum was taken
    f = out / "broken-checksum"
    shutil.copytree(valid, f)
    with open(f / "segments/s002/right.svo2", "ab") as fh:
        fh.write(b"extra bytes\n")

    # 4. position times go backwards
    f = out / "broken-pose-time"
    shutil.copytree(valid, f)
    part = f / "gnss/pose/part-0001.parquet"
    t = pq.read_table(part).to_pydict()
    t["t_ns"][100], t["t_ns"][101] = t["t_ns"][101], t["t_ns"][100]
    pq.write_table(pa.table(t, schema=pq.read_schema(part)), part, compression="zstd")
    rehash(f)

    # 5. right camera video of the last pass is gone
    f = out / "broken-missing-video"
    shutil.copytree(valid, f)
    (f / "segments/s003/right.svo2").unlink()


# --- results sample -----------------------------------------------------------

MISSING = {"B03-R12-T007", "B03-R14-T003"}
REPLANTED = {"B03-R13-T010"}


def faces_seen(row):
    """Which canopy faces the three sample passes saw (rows run north-south,
    row 1 is the westmost). Alley A11 sees R11's east face and R12's west face."""
    alleys = [11, 12, 13]
    out = []
    if row - 1 in alleys:
        out.append("west")
    if row in alleys:
        out.append("east")
    return out


def build_tree_map(rows, trees_per_row, blocks=("B03",)):
    out_blocks = []
    for bid in blocks:
        bnum = int(bid[1:])
        row_list = []
        for r in rows:
            trees = []
            for i in range(1, trees_per_row + 1):
                tid = f"{bid}-R{r:02d}-T{i:03d}"
                lat, lon = local_to_latlon(row_x(r), tree_y(i))
                e, n = utm39n(lat, lon)
                status = "missing" if tid in MISSING else "replanted" if tid in REPLANTED else "ok"
                trees.append({"tree_id": tid, "index": i, "lat": round(lat, 8), "lon": round(lon, 8),
                              "easting_m": e, "northing_m": n, "status": status})
            a = local_to_latlon(row_x(r), 0)
            b = local_to_latlon(row_x(r), tree_y(trees_per_row) + 1)
            row_list.append({"row_id": f"{bid}-R{r:02d}", "number": r,
                             "line": [[round(a[1], 8), round(a[0], 8)], [round(b[1], 8), round(b[0], 8)]],
                             "trees": trees})
        x0, x1 = row_x(rows[0]) - 2.1, row_x(rows[-1]) + 2.1
        y1 = tree_y(trees_per_row) + 2
        corners = [local_to_latlon(x, y) for x, y in [(x0, -1), (x1, -1), (x1, y1), (x0, y1), (x0, -1)]]
        out_blocks.append({
            "block_id": bid, "number": bnum, "crop": "apple", "variety": "Golden Delicious",
            "planting_year": 2016, "row_spacing_m": ROW_SPACING, "tree_spacing_m": TREE_SPACING,
            "numbering": {"row_1": "west", "tree_1": "south"},
            "polygon": [[round(lo, 8), round(la, 8)] for la, lo in corners],
            "rows": row_list})
    return {
        "schema_version": "tree_map/1.0", "version": 1, "frozen_at": "2027-03-20T12:00:00Z",
        "source_scan_id": uid("mapping-scan"),
        "farm": {"farm_id": FARM_ID, "name": "Quba Orchard", "country": "AZ", "region": "Quba",
                 "timezone": "Asia/Baku", "crs": "EPSG:32639",
                 "basemap_offset_m": {"east": 0.8, "north": -0.4}},
        "blocks": out_blocks}


def make_results(out, name, rows=SAMPLE_ROWS, trees_per_row=TREES_PER_ROW, blocks=("B03",),
                 photos_for=("B03-R12",), seen=faces_seen):
    run_id = uid(f"run-{name}")
    folder = out / name
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    tmap = build_tree_map(rows, trees_per_row, blocks)
    write_json(folder / "tree_map.json", tmap)
    k, k_lo, k_hi, fw = 1.22, 1.15, 1.30, 200

    cols = {c: [] for c in ["tree_id", "side", "observed", "visible_fruit", "confidence",
                            "photo_file", "boxes_json", "height_m", "canopy_width_m"]}
    qa_cols = {c: [] for c in ["row_id", "side", "passed", "observed_share", "fix_share",
                               "speed_ok", "exposure_ok", "issues"]}
    summary_blocks = []
    for block in tmap["blocks"]:
        brow = []
        for row in block["rows"]:
            r = row["number"]
            sides = seen(r)
            for side in ("west", "east"):
                ok = side in sides
                qa_cols["row_id"].append(row["row_id"])
                qa_cols["side"].append(side)
                qa_cols["passed"].append(ok)
                qa_cols["observed_share"].append(1.0 if ok else 0.0)
                qa_cols["fix_share"].append(0.95 if ok else None)
                qa_cols["speed_ok"].append(True if ok else None)
                qa_cols["exposure_ok"].append(True if ok else None)
                qa_cols["issues"].append(None if ok else "not_driven")
            for tree in row["trees"]:
                tid, i = tree["tree_id"], tree["index"]
                for side in ("west", "east"):
                    ok = side in sides
                    live = tree["status"] != "missing"
                    n = ((i * 37 + r * 11 + (0 if side == "west" else 7)) % 23) + 62
                    if tree["status"] == "replanted":
                        n = 4
                    fruit = (n if live else 0) if ok else None
                    photo = None
                    boxes = None
                    if ok and live and row["row_id"] in photos_for:
                        photo = f"photos/{tid}_{side}.jpg"
                        (folder / "photos").mkdir(exist_ok=True)
                        (folder / photo).write_bytes(TINY_JPEG)
                        boxes = json.dumps([[412, 233, 38, 40, 0.91], [530, 610, 35, 36, 0.87]])
                    cols["tree_id"].append(tid)
                    cols["side"].append(side)
                    cols["observed"].append(ok)
                    cols["visible_fruit"].append(fruit)
                    cols["confidence"].append((0.9 if live else 0.97) if ok else None)
                    cols["photo_file"].append(photo)
                    cols["boxes_json"].append(boxes)
                    cols["height_m"].append((1.4 if tree["status"] == "replanted" else 3.2) if ok and live else None)
                    cols["canopy_width_m"].append((0.6 if tree["status"] == "replanted" else 1.9) if ok and live else None)
        write_table(folder / "tree_counts.parquet", cols, {
            "tree_id": pa.string(), "side": pa.string(), "observed": pa.bool_(),
            "visible_fruit": pa.int64(), "confidence": pa.float64(), "photo_file": pa.string(),
            "boxes_json": pa.string(), "height_m": pa.float64(), "canopy_width_m": pa.float64()})
        write_table(folder / "qa.parquet", qa_cols, {
            "row_id": pa.string(), "side": pa.string(), "passed": pa.bool_(),
            "observed_share": pa.float64(), "fix_share": pa.float64(), "speed_ok": pa.bool_(),
            "exposure_ok": pa.bool_(), "issues": pa.string()})

        # totals, the same way the checker works them out
        by_tree = {}
        for j, tid in enumerate(cols["tree_id"]):
            by_tree.setdefault(tid, []).append(j)

        def totals(trees, sides_ok):
            slots = len(trees)
            missing = sum(t["status"] == "missing" for t in trees)
            observed = fruit = 0
            for t in trees:
                if t["status"] == "missing":
                    continue
                vals = [cols["visible_fruit"][j] for j in by_tree[t["tree_id"]] if cols["observed"][j]]
                if vals:
                    observed += 1
                    fruit += sum(vals)
            return {"tree_slots": slots, "trees_missing": missing, "trees_observed": observed,
                    "visible_fruit": fruit,
                    "visible_per_tree": round(fruit / observed, 1) if observed else None}

        all_trees = [t for row in block["rows"] for t in row["trees"]]
        for row in block["rows"]:
            t = totals(row["trees"], None)
            t.update(row_id=row["row_id"], qa_passed=len(seen(row["number"])) == 2)
            brow.append({"row_id": t.pop("row_id"), **t})
        bt = totals(all_trees, None)
        est_fruit = round(bt["visible_fruit"] * k)
        summary_blocks.append({
            "block_id": block["block_id"], **bt,
            "estimate": {"k": k, "fruit_weight_g": fw, "keep_rate": 1, "fruit": est_fruit,
                         "tonnes": round(est_fruit * fw / 1e6, 3),
                         "tonnes_low": round(bt["visible_fruit"] * k_lo * 180 / 1e6, 3),
                         "tonnes_high": round(bt["visible_fruit"] * k_hi * 220 / 1e6, 3)},
            "rows": brow})

    write_json(folder / "block_summary.json", {
        "schema_version": "block_summary/1.0", "run_id": run_id, "blocks": summary_blocks})
    write_json(folder / "run.json", {
        "schema_version": "results/1.0", "run_id": run_id, "scan_id": uid("scan-quba-b03-valid"),
        "farm_id": FARM_ID, "block_ids": list(blocks), "scan_kind": "preharvest",
        "scan_date": "2027-10-04", "tree_map_version": 1,
        "model_version": "apple-fruit-trunk@0.4.0", "pipeline_version": "0.2.0",
        "calibration": {"calibration_id": "k-golden-preharvest-2027a", "k": k, "k_ci_low": k_lo,
                        "k_ci_high": k_hi, "n_trees": 40, "method": "both_sides",
                        "measured_on": {"variety": "Golden Delicious", "scan_kind": "preharvest",
                                        "model_version": "apple-fruit-trunk@0.4.0"}},
        "started_at": "2027-10-04T09:00:00Z", "finished_at": "2027-10-04T09:41:00Z",
        "status": "complete", "privacy": {"faces_blurred": True},
        "notes": "Sample data, cut down to 4 rows of 12 trees."})
    return folder


def make_broken_results(out, valid):
    # 1. counts for a tree that is not in the tree map
    f = out / "broken-unknown-tree"
    shutil.copytree(valid, f)
    t = pq.read_table(f / "tree_counts.parquet")
    d = t.to_pydict()
    for k in d:
        d[k].append(d[k][-1])
    d["tree_id"][-1] = "B03-R15-T001"
    d["side"][-1] = "west"
    d["photo_file"][-1] = None
    d["boxes_json"][-1] = None
    pq.write_table(pa.table(d, schema=t.schema), f / "tree_counts.parquet", compression="zstd")

    # 2. block totals that don't add up
    f = out / "broken-totals"
    shutil.copytree(valid, f)
    s = json.loads((f / "block_summary.json").read_text())
    s["blocks"][0]["visible_fruit"] += 10
    write_json(f / "block_summary.json", s)

    # 3. faces not blurred, and a photo missing
    f = out / "broken-photos"
    shutil.copytree(valid, f)
    r = json.loads((f / "run.json").read_text())
    r["privacy"]["faces_blurred"] = False
    write_json(f / "run.json", r)
    (f / "photos/B03-R12-T001_west.jpg").unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", default=str(HERE.parent / "samples"))
    args = parser.parse_args()
    out = Path(args.out)
    cap, res = out / "capture", out / "results"
    for d in (cap, res):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
    valid = make_capture(cap, "quba-b03-valid")
    make_capture(cap, "quba-b03-recovered-after-power-cut", recovered=True)
    make_capture(cap, "quba-b03-no-wheel-sensor", wheel=False)
    make_broken_captures(cap, valid)
    vres = make_results(res, "quba-b03-preharvest")
    make_broken_results(res, vres)
    print(f"Samples written to {out}")


if __name__ == "__main__":
    main()
