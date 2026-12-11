# Scan format: from the tractor unit to the analysis

Version `capture/1.0`. Draft for review, 11 Dec 2026.

This is what the Trsee unit on the tractor hands over after a scan, and the only thing the analysis reads. It is the written-down version of the "capture bundle" in `docs/architecture.md` section 5.2, with the gaps filled in. The machine-checkable rules are in `schemas/capture/`; `check.py` checks a scan folder against them.

## What a scan is

The driver presses Start once and End once. Everything recorded in between is one scan, with one `scan_id` (a UUID the unit makes at Start, so it works without internet). A scan can cover more than one block.

While driving, the unit cuts the recording into **segments**: one segment per alley pass, from entering the alley to the headland turn. Short segments mean an upload can resume where it stopped, the analysis can start on early rows, and a power cut damages at most one segment.

## Folder layout

```text
<scan_id>/
  manifest.json                  what is in the scan; rewritten as the scan goes
  rig_calibration.json           camera and antenna offsets in force for this scan
  events.jsonl                   log: start, segments, warnings, end
  gnss/raw.ubx                   raw GNSS log, for correcting positions afterwards (PPK)
  gnss/pose/part-0001.parquet    position and heading, 20 to 50 times a second
  gnss/pose/part-0002.parquet    ... one part per 60 seconds or less
  sensors/wheel/part-0001.parquet   wheel-speed sensor (optional)
  sensors/imu/part-0001.parquet     motion sensor (optional)
  segments/s001/left.svo2        video from the left camera for alley pass 1
  segments/s001/right.svo2       video from the right camera
  segments/s001/frames.parquet   time of every frame, both cameras
  segments/s002/...
```

The first unit has two cameras, `left` and `right`, one per side of the tractor, as decided on 11 Dec. The format allows up to four (a second camera higher on each post would be `left_upper` and `right_upper`, per `docs/field-implementation.md`). One-camera scans pass the checker with a warning, because with up-and-down driving they miss every other row.

## manifest.json

The full list of fields, with what each means, is in `schemas/capture/manifest.schema.json`. The main ones:

| Field | Meaning |
| --- | --- |
| `scan_id` | UUID made at Start |
| `status` | `recording`, `complete` or `recovered` (see below) |
| `unit_serial`, `sw_version` | which unit and software, for example `TRS-U001`, `0.3.2` |
| `farm_id`, `block_ids` | for example `quba-orchard`, `["B03", "B04"]` |
| `tree_map_version` | the tree map the unit used to name rows; `null` on a farm's first mapping scan |
| `scan_kind` | `mapping` (dormant trees), `fruitlet` (July), `preharvest` (October), `test` |
| `operator_id` | the driver as a short ID like `driver-01`, never a name |
| `started_at`, `ended_at`, `end_reason` | times in UTC; why it stopped (`driver`, `auto_stationary`, `ignition_off`, `power_loss`, `storage_full`) |
| `cameras` | each camera: ID, side, model, serial, resolution, frames per second, codec, portrait or landscape |
| `gnss` | receiver, where corrections came from (`ntrip:AzPOS`, `base:farm` or `none`), whether a raw log was kept, share of time with a good fix |
| `sensors` | `wheel` and `imu`, each true or false |
| `privacy.faces_blurred` | true once faces in the video are blurred |
| `segments` | one entry per alley pass (below) |
| `files_sha256` | a checksum for every closed file, so uploads can be checked |

Each segment says which alley was driven, which row each side camera saw, the direction, start and end time, average speed, dropped frames, its video files and its frame index.

**Alleys and rows.** Alley `B03-A12` runs between rows `B03-R12` and `B03-R13`. `A00` is outside row 1. Driving north in `B03-A12`, the left camera sees row 12 and the right camera sees row 13 (with row 1 the westmost); driving south it is the other way round. The checker makes sure the rows each segment names are the two either side of its alley.

## Times

Every time inside the files is `t_ns`: nanoseconds since 1 January 1970, UTC, on the unit's clock, which the GNSS time pulse keeps correct. Times in the manifest are written as text, for example `2027-10-04T07:12:03Z`. The camera and GNSS clocks should agree within 5 ms; the manifest records the largest gap seen.

## Tables

Positions, wheel and motion readings, and frame times are Parquet tables (a compact file format for tables that pandas, DuckDB and most data tools read). One row of each is described in `schemas/capture/`:

| Table | Columns |
| --- | --- |
| `gnss/pose` | `t_ns, lat, lon, alt_m, easting_m, northing_m, heading_deg, speed_mps, fix_type, h_acc_m, source` |
| `sensors/wheel` | `t_ns, ticks, speed_mps` |
| `sensors/imu` | `t_ns, ax, ay, az, gx, gy, gz` |
| `segments/sNNN/frames` | `t_ns, camera_id, frame_no, exposure_us, gain_db` |

Easting and northing are metres in UTM zone 39N (EPSG:32639), which covers Quba. `source` says where a position came from: `rtk`, `ppk` (corrected afterwards), `gnss` (plain), `dead_reckoning` (carried on from wheel and motion sensor under the canopy) or `visual` (from the camera images).

**The wheel-speed sensor is optional.** Whether we keep it or work out speed from the images is still open, so a scan without wheel data is valid. The manifest says which: `sensors.wheel` is true or false.

## Surviving an engine stop

The most likely way to lose a scan is the power going: the engine stalls, or the driver turns the key before pressing End. The format is built so that at most the last few seconds are lost.

1. **At Start** the unit writes `manifest.json` with `status: "recording"` and no segments.
2. **While recording**, files that are still open end in `.partial`, for example `segments/s003/left.svo2.partial`. Position and sensor tables are written in parts of 60 seconds or less, so the open part is the only one at risk.
3. **When a segment closes**, the unit renames its files to their final names, takes their checksums, adds the segment to the manifest and rewrites the manifest safely: it writes `manifest.json.tmp` and renames it over the old one, so the manifest is never half-written.
4. **`events.jsonl`** gets one line per event, flushed straight away.
5. **At End** the unit closes everything, sets `status: "complete"`, `ended_at` and `end_reason`, and writes the manifest a last time.

If the power goes before End, the folder is left with `status: "recording"` and some `.partial` files. **The checker refuses such a folder**: it must not go to the analysis as it is. When the unit starts again it finds the scan and recovers it:

- it keeps what it can of the open segment: the video up to the cut and a frame index rebuilt from the video's own frame times. It renames the files, and adds the segment with `complete: false`;
- the open sensor parts are closed the same way;
- it drops a last log line that was cut off mid-write, and adds a `recovery` event;
- it sets `status: "recovered"`, `end_reason: "power_loss"`, `ended_at` to the time of the last data that survived, and fills in `recovery` (when it recovered, which segment was cut short).

A recovered scan is valid. The checker shows a warning so someone knows one alley pass is shorter, and the scan summary lists that alley for a re-drive. If the unit cannot rescue the open segment at all, it leaves it out and says so in `recovery.note`.

Whether the video file of a cut segment can be read up to the cut is an assumption. The power-cut test in milestone M1 (20 ignition-offs, 10 engine starts) should check it.

## Personal data

Following the 11 Dec data rules check:

- The scan holds no names or phone numbers. The driver is `operator_id` (`driver-01`); names live in the team list in the cloud, apart from scan data.
- Workers walking in the rows are caught on video, and faces count as personal data. Faces must be blurred before video is uploaded. `privacy.faces_blurred` records whether that has happened; the checker warns while it is false.

## Checks the schema can't express

`check.py` also checks, among other things: every listed file exists and matches its checksum; no `.partial` files are left in a finished scan; times only go forward and fall inside the scan; every segment has video and frames for every camera, and frames fall inside the segment; positions exist during every segment; the rows each segment names match its alley; and the calibration covers every camera.
