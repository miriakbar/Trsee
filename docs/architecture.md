# Trsee system architecture

Status: draft for discussion, 9 Dec 2026. Builds on the "System architecture" section of `docs/product-vision-mvp-architecture.pdf` (the plan). Where this document disagrees with the plan, it says so in [Where this differs from the plan](#where-this-differs-from-the-plan).

Team assumed: one embedded engineer and one data scientist. Nobody on the team builds backend, frontend or devops full time; section 4 covers how to fill that gap.

## Contents

1. [The process end to end](#1-the-process-end-to-end)
2. [Components](#2-components)
3. [Edge vs cloud, data volumes, costs](#3-edge-vs-cloud-data-volumes-costs)
4. [Who owns what](#4-who-owns-what)
5. [Build plan, interfaces, risks](#5-build-plan-interfaces-risks)
6. [Where this differs from the plan](#where-this-differs-from-the-plan)
7. [Open questions](#open-questions)

## Assumptions

These numbers drive the sizing below. Most come from the prototypes' sample data, so check them against the real pilot farm.

| Item | Value used | Source |
| --- | --- | --- |
| Pilot farm | Quba Orchard, 5.1 ha, 6 blocks | README, prototypes |
| Row spacing | 4.2 m | `prototypes/web-dashboard/index.html` (`RS`) |
| Tree spacing in row | 1.6 m | same file (`SP`) |
| Block shape | about 24 rows of 80 m | same file (`BL`) |
| Tree slots | about 7,200 (about 1,400 per ha) | 6 blocks x 24 rows x 50 trees |
| Row length, total | about 11.5 km | 6 x 24 x 80 m |
| Mean fruit weight | 200 g, editable by the owner | prototype (`fw`) |
| Hidden-fruit factor | 1.22, from 40 hand-counted trees | prototype, shared context |
| July-to-harvest keep rate | 0.74 | prototype (`KEEP`) |
| Scan speed | 4 to 6 km/h; 5 km/h (1.4 m/s) used below | assumption |
| Scans per season | 3: dormant mapping (Feb to Mar), fruitlet (July), pre-harvest (October) | plan and prototype |
| Connectivity | 4G with weak uplink in the orchard; Wi-Fi possibly at the farm yard | assumption, to confirm on site |

## 1. The process end to end

```mermaid
flowchart LR
  subgraph Setup["Once per farm"]
    A1["Draw blocks on satellite map"] --> A2["Mapping scan, dormant trees"]
    A2 --> A3["Trunk positions, row lines, tree IDs"]
    A3 --> A4["Review and freeze tree map v1"]
  end
  subgraph Run["Each scan"]
    B1["Driver: Start"] --> B2["Unit records cameras, GNSS, wheel, IMU"]
    B2 --> B3["Row passes split at headland turns"]
    B3 --> B4["Driver: End"]
  end
  subgraph Proc["Processing"]
    C1["Detect fruit and trunks"] --> C2["Track across frames"]
    C2 --> C3["Match trunks to tree map"]
    C3 --> C4["Assign fruit to trees, per side"]
    C4 --> C5["Apply calibration, forecast"]
  end
  subgraph Out["Results"]
    D1["Dashboard and phone app"]
    D2["PDF and Excel reports"]
  end
  A4 --> C3
  B4 --> C1
  C5 --> D1
  C5 --> D2
```

### 1.1 Setup: map the farm once

The tree map is the backbone of the product. Every count, every July vs October comparison and every missing-tree flag hangs off a stable tree ID such as `B03-R12-T047`. If IDs shift between scans, nothing downstream can be trusted. So setup is a real step, not a form.

1. **Blocks.** The owner or a Trsee technician draws block outlines on the satellite map in the web app, or walks the corners with the unit's GNSS. Each block gets crop, variety, planting year, nominal row spacing and tree spacing, and the row numbering rule (for example: row 1 is the westmost row, tree 1 is at the south end).
2. **Mapping scan.** The tractor drives every alley once with the unit recording. Dormant trees (Feb to Mar) give the cleanest trunk view, which fits the MVP season.
3. **Build the map.** Processing detects trunks, places each one in a local metric frame (UTM zone 39N, EPSG:32639, covers Quba), fits a straight line (or a polyline for curved rows) per row, and orders trunks along it.
4. **Tree slots, not trees.** Each row gets slots at the observed trunk positions. Where the gap between trunks is more than about 1.5x the nominal spacing, the map inserts an empty slot marked `missing`. A slot keeps its ID forever. A replanted tree fills its old slot; it does not renumber the row.
5. **Review and freeze.** A technician checks the map in the admin view (counts per row against a quick walk count of a few rows, fixes merged or split trunks) and freezes it as tree map version 1. Later scans match to a frozen version; edits create version 2.

**Georeferencing.** Tree positions come from RTK or PPK-corrected GNSS, not from the satellite image. Esri World Imagery can be off by a metre or more in this region, so the dashboard should draw trees at their measured positions and allow a manual basemap offset per farm rather than snapping trees to the picture.

### 1.2 Each scan run

```mermaid
sequenceDiagram
  participant D as Driver (tablet)
  participant U as Trsee Unit
  participant C as Trsee Cloud
  D->>U: Opens app on unit Wi-Fi
  U-->>D: Ready: block found by GPS, cameras OK, fix type, storage free
  D->>U: Start
  U->>U: New scan_id, record per row pass
  U-->>D: Rows done, speed, one health line (no counts, no video)
  D->>U: End
  U->>U: Close files, write manifest
  U-->>D: Summary: rows covered, rows to redo
  U->>C: Upload when there is signal (resumable)
  C->>C: Process, then publish results
```

- **Start.** The tablet connects to the unit's own Wi-Fi, never to the internet. The unit checks cameras, GNSS fix, clock sync and free storage, and finds the block by GPS-in-polygon. Start creates a `scan_id` (UUID generated on the unit, so it works offline) and starts recording.
- **During the run.** The driver sees rows done, speed (with a warning above the speed limit for the current scan type) and one health line. No camera feed and no live counts. Rows done comes from geometry: the unit knows the row lines from the tree map, so it marks an alley "entered" when the tractor is inside the block and heading along the row direction within about 15 degrees, and "done" after a headland turn (heading change over about 150 degrees) or leaving the polygon.
- **Recording.** Each alley pass is its own segment with its own files. Short files make uploads resumable, let processing start on early rows, and limit damage if power drops.
- **End.** The driver presses End once and confirms. The unit closes files, writes a manifest per scan, and shows a summary that lists rows that were skipped or driven too fast. If the driver forgets End, the unit ends the scan by itself after the tractor is stationary for 10 minutes or the ignition goes off.
- **After End.** Files queue for upload or local processing (see section 3 for which, and when).

### 1.3 Processing pipeline

The same pipeline code runs on a GPU machine in the pilot and on the unit later (section 3). It works per row pass, per camera, then merges.

```mermaid
flowchart TD
  F["Frames: left image + depth, per camera"] --> DET["Detector: fruit, trunk"]
  F --> POSE["Camera pose per frame: GNSS/INS + wheel + extrinsics"]
  DET --> DF["Depth filter: keep near row only"]
  DF --> TRK["Tracker with ego-motion prior"]
  POSE --> TRK
  TRK --> P3["Fruit and trunk tracks with 3D position in row frame"]
  P3 --> TM["Match trunk tracks to tree map slots"]
  TMAP[("Frozen tree map")] --> TM
  TM --> ASG["Assign fruit to trees by along-row position"]
  ASG --> FACE["Per tree, per side: visible count"]
  FACE --> CAL["Hidden-fruit factor, fruit weight, keep rate"]
  CAL --> RES["tree_count, block summary, photos with boxes, QA flags"]
```

1. **Detection.** One YOLO-family detector with at least two classes, `fruit` and `trunk`. July fruitlets are small and green on green, so they likely need their own model weights and tiled inference at full resolution; October apples can run at lower input size.
2. **Depth filter.** The stereo camera gives depth per pixel. Detections beyond the near row (for example deeper than about 2.8 m, the back of the near row's canopy, when the lens is about 0.8 m from the canopy face in 4.2 m rows; see `docs/field-implementation.md`) are dropped. This stops fruit on the next row, seen through gaps, from being counted twice.
3. **Tracking.** Each fruit is seen in many frames: at 1.4 m/s and 15 fps the camera moves about 9 cm per frame, and a fruit stays in view for 20 to 30 frames. A tracker (ByteTrack or similar) links detections into tracks; one track is one fruit. The tractor's motion is known from odometry, so the expected pixel shift of a fruit at depth Z is close to `focal_px * speed * dt / Z`. Feeding that into the tracker's motion model removes most identity switches. Tracks shorter than a minimum length are dropped as noise.
4. **3D position.** Each track gets a position in the row frame: distance along the row `s`, height, and depth. This uses the camera pose (GNSS/INS position, heading, wheel odometry, plus the measured camera-to-antenna offset).
5. **Trunk-to-tree matching.** Trunk tracks give a list of `s` positions along the row. Matching them to the frozen map's slots is a 1D ordered alignment: a small offset and scale correction plus dynamic programming or Hungarian assignment, with the order of trunks fixed. GNSS only has to identify the alley (4.2 m apart, easy even for plain GPS) and keep along-row error under half a tree spacing (0.8 m), which is where RTK helps. Trunk order then fixes any remaining drift. Slots with no matched trunk in two consecutive scans become `missing` candidates for review.
6. **Fruit-to-tree assignment.** A fruit belongs to the tree whose trunk is nearest along the row, with boundaries at the midpoint between trunks. At 1.6 m spacing canopies merge, so per-tree counts are noisier than row and block totals. The dashboard should present per-tree numbers as indicative and block totals as the forecast basis.
7. **Both sides of the row.** Each row is seen from two alleys. Fruit near the middle of the canopy can be seen from both. MVP rule: store visible counts per tree per side, and let the hidden-fruit factor absorb both hidden fruit and the overlap between sides. A true 3D de-duplication (merge fruit from both sides by position) needs about 5 cm alignment between passes, which only holds with RTK fix and good calibration; keep it for later.
8. **Calibration.** On hand-counted trees, the factor is `k = sum(hand counts) / sum(visible counts)`, a ratio of sums, with a bootstrap confidence interval. It is tied to the exact method that produced the visible count: both sides or one side, model version, scan stage. Changing any of those means recalibrating. The 1.22 in the prototype is only valid for the combination it was measured on, which should be recorded with it.
9. **Forecast.** `tonnes = sum(visible per tree) x k x fruit_weight_g / 1e6`, times 0.74 for a July scan. The range comes from the confidence interval on `k` and an owner-supplied range on fruit weight. Fruit weight is the bigger unknown until a sizing model exists; at minimum, ask the owner to weigh a sample at the October scan.
10. **QA flags.** Per row and per side: share of tree slots observed, GNSS fix quality, speed out of range, exposure problems (backlit sun, dust on the lens). Rows that fail are listed in the scan summary for a re-drive, and their trees are greyed out on the map instead of showing low counts.
11. **Outputs.** One `tree_count` row per tree per scan, block and row summaries, one best photo per tree per side with the detection boxes stored as JSON (the dashboard draws the boxes, so they can be toggled), and the QA flags.

### 1.4 Results and reports

- Processing writes results into the database in one transaction per scan, then marks the scan `published`. The dashboard and phone app only read published scans, so owners never see a half-processed scan.
- The web dashboard and phone app read the same API: farm summary, map layer (one point per tree with count, status, change since July), tree detail (counts per side, photos, history), block report, scans list.
- Reports (PDF and Excel per block or per scan) are generated by a worker from the same published data, so the report and the screen always match.
- Reprocessing an old scan with a new model creates a new result version. The dashboard shows the latest; the old one stays for comparison and audit.

## 2. Components

```mermaid
flowchart LR
  subgraph Tractor["Tractor"]
    CAM1["Stereo camera left"] --> BOX["Compute: Jetson Orin NX"]
    CAM2["Stereo camera right"] --> BOX
    GNSS["GNSS RTK + IMU"] --> BOX
    WHL["Wheel speed sensor"] --> GNSS
    PWR["12 V tractor power, ignition sense, UPS"] --> BOX
    BOX --- SSD[("NVMe SSD 2 TB")]
    BOX --- RTR["4G router + Wi-Fi AP"]
    TAB["Driver tablet"] -.-|unit Wi-Fi| RTR
  end
  BASE["Farm GNSS base, optional"] -.-|RTCM or logs for PPK| GNSS
  RTR -->|4G or yard Wi-Fi| API
  subgraph Cloud["Trsee Cloud"]
    API["API + auth"] --> DB[("Postgres + PostGIS")]
    API --> OBJ[("Object storage")]
    Q["Job queue"] --> GPU["GPU workers: pipeline, reports"]
    GPU --> DB
    GPU --> OBJ
  end
  WEB["Web dashboard"] --> API
  PHONE["Phone app"] --> API
  ADM["Admin"] --> API
```

### 2.1 Trsee Unit (on the tractor)

| Part | Choice | Why |
| --- | --- | --- |
| Cameras | 2x Stereolabs ZED X (GMSL2, global shutter, built-in IMU), one per side | Global shutter avoids motion smear at tractor speed. Stereo depth is what makes the near-row filter work. Two cameras see both rows of an alley at once (see below). |
| Compute | ZED Box Orin NX 16 GB (as in the plan) | Native GMSL2 inputs and hardware sync for two ZED X cameras, hardware H.265 encoder, enough GPU for detection later. |
| GNSS | simpleRTK2B Fusion (u-blox ZED-F9R) with a multi-band antenna on the cab roof | RTK-capable, and does its own dead reckoning with IMU and wheel ticks under canopy. |
| Odometry | Wheel speed sensor (hall or inductive on a wheel, or the tractor's speed signal), wired into the F9R | Keeps along-row position steady when GNSS degrades under canopy. Also feeds the tracker's motion prior. |
| Storage | 2 TB industrial NVMe | Holds about 50 full-farm scans of raw video at the rates in section 3. |
| Power | 12 V from tractor via a wide-input DC-DC with ignition sense, plus a small UPS (supercap or LiFePO4) for 60 s of clean shutdown | Cranking dips and ignition-off without shutdown are the most likely causes of corrupted files. |
| Connectivity | 4G router with Wi-Fi AP (Teltonika class) | The AP serves the tablet. The 4G link carries NTRIP corrections, telemetry and uploads. Joins yard Wi-Fi as a client when in range. |
| Time | GNSS PPS into the Orin, chrony disciplining the system clock | At 1.4 m/s, 10 ms of clock error is 1.4 cm of position error. Target under 5 ms between camera timestamps and GNSS. |
| Enclosure | IP65 box for compute in the cab; front tool bar on the front weight bracket with two side-facing camera enclosures (sun hoods, wire-rope dampers, spring-hinged uprights), per `docs/field-implementation.md` | Quba summers reach 30 to 35 C in the shade; a box in the sun gets much hotter and the Orin throttles. Dust on lenses is a daily issue. |

**Why two cameras instead of one.** With one side-looking camera and the usual serpentine driving pattern (up one alley, down the next), the camera faces the same row on the way up and on the way back. That covers both faces of every other row and misses the rows in between completely. Getting both faces of every row with one camera means driving every alley twice. Two cameras, one per side, cover both faces of every row by driving every alley once. On this farm that is the difference between about 12 km and about 24 km of driving per scan. The second camera costs far less than the extra tractor and driver hours over a season.

**Why RTK, and why not depend on it.** Trees are 1.6 m apart. Plain GNSS is off by 1 to 3 m, worse under canopy, which is enough to put a fruit on the wrong tree. RTK brings that to a few centimetres with a fix and tens of centimetres in float. But the pipeline does not need centimetres everywhere: row geometry tells it which alley, and trunk order corrects along-row drift. RTK matters most for two things: building the tree map, and keeping tree IDs identical between the July and October scans. Recommended setup:

- Every unit gets the RTK receiver. The cost over a good non-RTK receiver is small.
- Always log raw GNSS observations (UBX RXM-RAWX). Processing is not real-time, so positions can be corrected afterwards (PPK) against a base station log. This removes the need for live 4G in the orchard.
- Corrections: AzPOS NTRIP over 4G where signal allows; otherwise a cheap base station at the farm (a second F9P on a fixed mount, surveyed in once). The plan asks what the ZED Box Orin Nano with F9P in the 7 Dec cart was for; a farm base station is a good use for the F9P.

**Camera calibration.** Intrinsics come from the factory. Extrinsics (camera to GNSS antenna offset and rotation) are measured on mounting. With the cameras on the front tool bar and the antenna on the cab roof, the lever arm is about 3.4 m forward, 0.3 m to each side and 1.55 m down, so a 1° heading error moves a tree by about 6 cm; each frame uses the full roll, pitch and heading from the F9R. Extrinsics are checked with a self-test: drive one row in both directions and compare trunk positions from each side. They should agree within about 10 cm. A larger gap means the offset, the clock sync or the mount has moved. A 2-minute check against fixed targets in the yard at the start of each scan day catches a knocked camera before the scan.

### 2.2 Driver app (tablet)

- Served by the unit itself as a web app (PWA) over the unit's Wi-Fi. No app store, no internet, and it updates with the unit software, so the tablet and the unit can never be on mismatched versions.
- Screens as in `prototypes/phone-app` (Ready, Scanning, End, Summary), in Azerbaijani first.
- Talks only to the unit's local API (section 5.2).
- A technician mode, behind a PIN, shows the live camera view for mounting and calibration.

### 2.3 Cloud backend

| Part | Role |
| --- | --- |
| API and auth | Units register scans and upload; dashboard, phone app and admin read results. Roles: owner, agronomist, operator, Trsee admin (as in the plan). |
| Postgres + PostGIS | Farms, blocks, tree map, scans, per-tree results, calibrations, ground truth. |
| Object storage | Raw video segments, GNSS logs, per-tree photos, model files, reports. Raw video moves to a cold tier after 90 days. |
| Job queue + GPU workers | Run the pipeline on uploaded scans (pilot mode), build summaries, render reports. |
| Parquet files per scan | Frame-level detections and tracks. These are millions of rows per scan (see below), so they live as files next to the video, not in Postgres. The data scientist queries them directly with DuckDB or pandas. |

**Data volume that drives the split.** One full-farm scan with two cameras at 15 fps is about 12 km / 0.09 m x 2 = 270,000 frames, and at 20 to 40 fruit per frame that is 5 to 10 million detections. Fine in Parquet, wasteful in Postgres.

**Schema sketch.** Columns are indicative; positions are PostGIS geometry in EPSG:32639 with WGS84 copies for the map.

```sql
farm            (id, org_id, name, country, region, timezone, basemap_offset_m)
block           (id, farm_id, code, crop, variety, planting_year,
                 row_spacing_m, tree_spacing_m, polygon geometry)
tree_map        (id, block_id, version, frozen_at, source_scan_id)
orchard_row     (id, tree_map_id, number, line geometry, start_end)
tree            (id, tree_map_id, orchard_row_id, index, code,               -- code e.g. B03-R12-T047
                 position geometry, status)                          -- ok | missing | dead | replanted
unit            (id, serial, hw_variant, sw_version, model_version, rig_calibration_id, last_seen)
rig_calibration (id, unit_id, created_at, extrinsics jsonb, intrinsics jsonb, check_residual_m)
scan            (id, unit_id, block_ids, tree_map_id, kind,          -- mapping | fruitlet | preharvest
                 started_at, ended_at, operator, status,             -- recording | uploading | processing | published | failed
                 manifest_uri, gnss_quality jsonb)
scan_segment    (id, scan_id, orchard_row_id, camera_side, direction, started_at, ended_at,
                 video_uri, frames, qa jsonb)
frame_index     (scan_id, uri_of_parquet)                            -- frames and detections live in Parquet
model_version   (id, crop, task, version, weights_uri, trained_on_dataset, eval jsonb)
pipeline_run    (id, scan_id, model_version_id, pipeline_version, calibration_id,
                 started_at, status)                                 -- one scan can have many runs
tree_count      (pipeline_run_id, tree_id, side,                     -- side: A | B
                 visible_fruit, track_ids_uri, confidence, observed bool,
                 photo_uri, boxes jsonb)
tree_estimate   (pipeline_run_id, tree_id, visible_total, est_fruit, est_kg)
calibration     (id, crop, variety, scan_kind, model_version_id, method,   -- both_sides | one_side
                 k, k_ci_low, k_ci_high, n_trees, created_at)
ground_truth    (id, tree_id, date, scan_kind, hand_count, counted_by, split) -- split: calibration | validation
report          (id, scan_id, pipeline_run_id, kind, uri, created_at)
```

### 2.4 Web dashboard and phone app

The prototypes already define what the owner sees. The data they need, mapped to the schema:

| Screen | Needs |
| --- | --- |
| Overview | Totals per farm and block (trees, missing, fruit per tree, tonnes with range), latest scan, change since July |
| Map | One point per tree: position, status, visible count vs farm average, July vs October change |
| Tree panel / tree sheet | Counts per side, best photo per side with boxes, history across scans |
| Blocks and rows | Fruit per tree by row, weak rows, missing list |
| Scans | Scan list with status, coverage and QA flags |
| Reports | PDF and Excel built from one `pipeline_run` |
| Settings | Fruit weight per variety, factor shown read-only with its date and tree count |

The map should load one compact payload per block (about 1,200 trees, a few tens of kB as JSON), not one request per tree.

### 2.5 Model training loop

```mermaid
flowchart LR
  R[("Raw video from scans")] --> S["Sample frames: random + low confidence + new conditions"]
  S --> L["Label in CVAT, pre-labelled by current model"]
  L --> V["Dataset version: immutable manifest + hash"]
  V --> T["Train on cloud GPU"]
  T --> E1["Frame metrics: precision, recall per class"]
  T --> E2["Count metrics vs hand-counted validation trees"]
  E1 --> G{"Better on both?"}
  E2 --> G
  G -->|yes| M["New model_version, roll out"]
  G -->|no| S
```

- **Labelling.** CVAT (self-hosted, free) or a managed tool. Pre-label with the current model and correct, which is several times faster than drawing boxes from scratch. Label trunks and fruit; for fruit, label partially hidden fruit as fruit, and agree a written rule for fruit cut by the frame edge.
- **Dataset versions.** Each dataset is a manifest file (frame IDs, label file hashes, split) stored in object storage and never edited. A model records which manifest it was trained on. DVC is optional; the manifest is the minimum.
- **Splits by place, not by frame.** Train, validation and test splits are split by block and row, never by random frames. Neighbouring frames are nearly identical, so a random split inflates scores.
- **Two levels of evaluation.** Frame level (precision and recall at a fixed IoU) tells you the detector improved. Count level (visible count vs hand count per tree, through the full pipeline) tells you the product improved. Only count-level gains justify a rollout.
- **MVP accuracy check.** The plan's targets: tree count at least 98% against a walk count, fruit count within plus or minus 10% of hand counts on sample trees. To make that a fair test:
  - Hand-count more trees than the 40 used for the factor. Suggestion: 60 trees, stratified across blocks and vigour (weak, average, strong). Fit `k` on 40, report error on the other 20. Fitting and testing on the same 40 trees will always look good.
  - Report per-tree error (median and 90th percentile absolute error) and block-level bias separately. Per-tree error will be much larger than 10%; block-level bias is what the forecast depends on.
  - Repeatability test: two scans of the same block on the same day should agree within about 5% per block. If they do not, the problem is tracking or coverage, not the factor.
  - The final check is harvest: forecast tonnes per block vs weighed harvest per block in October.

## 3. Edge vs cloud, data volumes, costs

### 3.1 Data volume per hectare

Figures for the pilot farm geometry (two cameras, every alley once, 5 km/h).

| Quantity | Per hectare | Pilot farm (5.1 ha) | Notes |
| --- | --- | --- | --- |
| Alley length driven | about 2.35 km | about 12 km | 25 alleys x 80 m x 6 blocks |
| Driving time in alleys | about 28 min | about 2.4 h | plus headland turns, about 150 turns; total 3.5 to 4 h |
| Raw video, H.265, both cameras | about 7.5 GB | about 38 GB | stereo pair at 1920x1200, 15 fps, 16 to 20 Mbps per camera |
| Raw video, lossless | about 10x more | 300+ GB | short calibration clips only |
| GNSS, IMU, wheel logs | under 50 MB | under 250 MB | |
| Results: counts, tracks, boxes (Parquet) | about 15 MB | about 75 MB | |
| One photo per tree per side, 1280x800 JPEG | about 0.4 GB | about 2.2 GB | about 150 kB each |

Upload time at an assumed rural 4G uplink of 3 to 10 Mbps:

- Results and photos (about 2.3 GB): 30 to 100 minutes. Works over 4G.
- Raw video (about 38 GB): 9 to 28 hours. Does not work over 4G. Needs fast yard Wi-Fi overnight, or carrying the SSD.

Per season (3 scans), raw video is about 115 GB per farm. That is cheap to store; the cost is moving it.

### 3.2 Where processing runs

The plan puts all counting on the tractor. That is the right end state, but the wrong place to start.

**Pilot mode: record on the unit, process on a GPU machine.**

- The unit records everything (video, GNSS raw, IMU, wheel). Raw video comes off by SSD swap or yard Wi-Fi.
- The pipeline runs on a GPU box, either an office workstation with one RTX 4090 class card or rented cloud GPUs.
- Why: the data scientist will rewrite detection, tracking and matching many times in the first season. Every change can be re-run on every recorded scan. On the tractor, every change needs a new field run.
- Cost: results are not "same day" unless the farm yard has fast Wi-Fi or someone drives the SSD in. For a pilot with the team on site, that is acceptable. Promise next-day results in the pilot, not same-day.

**Production mode: process on the unit, upload results.**

- The same pipeline, packaged as a container with TensorRT engines, runs on the Orin. The unit uploads results and photos (about 2.3 GB per farm scan, fine over 4G), plus a sample of raw video (for example 5% of row passes, chosen at random, plus rows flagged by QA) for training.
- It can run live during the scan or in a burst after End. Live is preferable, because after End the tractor usually switches off and the unit loses power. Whether the Orin NX keeps up with two cameras at 15 fps (detection plus depth) is unknown until benchmarked; dropping to 10 fps or processing depth only inside detection boxes are the fallbacks. This is the exit test for milestone M5.
- Cloud keeps the ability to reprocess any scan for which raw video was kept.

The switch from pilot mode to production mode is a deployment change, not a rewrite, as long as the pipeline is written from day one to read the capture bundle format in section 5.2 and nothing else.

### 3.3 Cost ballpark

Per unit hardware. Prices are rough list prices from memory, in EUR, and need real quotes, including import costs to Azerbaijan.

| Component | Ballpark |
| --- | --- |
| 2x ZED X stereo camera | 1,100 to 1,400 |
| ZED Box Orin NX 16 GB | 1,700 to 2,200 |
| simpleRTK2B Fusion + multi-band antenna | 300 to 500 |
| Wheel speed sensor and wiring | 50 to 150 |
| 2 TB industrial NVMe | 150 to 300 |
| 4G router with Wi-Fi | 150 to 300 |
| Power: DC-DC with ignition sense, UPS, fusing | 150 to 300 |
| Enclosure, front tool bar, mounts, GMSL cables, lens hoods | 400 to 900 |
| Driver tablet | 200 to 350 |
| **Unit total** | **about 4,200 to 6,400** |
| Farm base station (optional): F9P, antenna, mount | 300 to 600 |

Running costs for a 2 to 3 farm pilot:

| Item | Ballpark |
| --- | --- |
| Managed Postgres + auth + storage (for example Supabase Pro, EU region) | 25 to 100 per month |
| Object storage for raw video, about 0.5 to 1 TB | 10 to 25 per month |
| GPU processing, rented: one farm scan takes a few GPU-hours | under 10 per scan |
| or: GPU workstation bought once (RTX 4090 class) | 3,000 to 4,000 one-off |
| 4G data plan per unit | local tariff, low |
| AzPOS NTRIP subscription | unknown, to ask |
| Labelling, if outsourced | the largest variable cost; first 1,500 to 2,500 labelled frames in-house with pre-labels is cheaper while the label rules settle |

The GPU workstation is the better buy for the pilot: raw video arrives on SSD anyway, and the data scientist needs a fast local machine for training.

## 4. Who owns what

| Area | Embedded engineer | Data scientist |
| --- | --- | --- |
| Rig mechanics, front tool bar, mounts, enclosure, thermal | Owns | Reviews field of view and distance to canopy |
| Power, ignition sense, clean shutdown | Owns | |
| Cameras: drivers, sync, exposure settings, recording | Owns | Sets image requirements (resolution, fps, exposure limits) |
| Camera extrinsics and the two-direction self-test | Owns the procedure | Owns the residual check in the pipeline |
| GNSS, RTK, NTRIP, base station, PPK | Owns | |
| Wheel odometry, IMU, fused pose output | Owns | Consumes |
| Time sync | Owns | Verifies in data |
| Capture service, segmenting per row pass, manifest | Owns | Shared definition of the format |
| Local API and driver tablet app | Owns | |
| Sync agent: upload, retries, config and model pull | Owns | |
| Unit OS, updates (OTA) with rollback, health telemetry | Owns | |
| Detection models, labelling rules, datasets | | Owns |
| Tracking, depth filter, 3D positioning | | Owns |
| Tree map building and trunk-to-tree matching | Shares row geometry and headland logic | Owns |
| Calibration factor, forecast maths, QA flags | | Owns |
| Accuracy metrics and evaluation harness | | Owns |
| Hand-count protocol and field test plan | Shares | Shares |
| Porting the pipeline to the Orin (TensorRT, containers, throughput) | Shares: packaging, performance | Shares: model export, accuracy parity |
| Capture and results contracts (section 5.2) | Shares | Shares |

**Not covered by either person.** Backend API and database, auth and roles, the web dashboard and phone app as production software (the prototypes are single HTML files with sample data), PDF and Excel reports, the admin panel, hosting, backups, monitoring and security. That is a full role on its own. Suggestion:

1. **Use managed services for the boring parts.** Supabase (Postgres with PostGIS, auth, row-level security per farm organisation, S3-compatible storage with resumable uploads) in an EU region removes most of the backend and devops work. Supabase Studio serves as a stopgap admin panel for the Trsee team during the pilot. If data must stay in Azerbaijan, the same stack can be self-hosted on a local provider, at a higher ops cost.
2. **Hire one full-stack contractor** to turn the prototypes into a real web app against that database, plus report generation. The contractor works to the results contract in section 5.2, so the data scientist's pipeline and the dashboard can be built in parallel.
3. **Keep schema ownership in-house.** The data scientist owns the results tables; the contractor owns the API and UI. Schema changes go through a short written change note.
4. **Field help for hand counts.** Counting 60 trees by hand at about 20 to 30 minutes each is two people for a day or more per scan. Plan local seasonal help; the two engineers should not spend their field days counting apples.

## 5. Build plan, interfaces, risks

### 5.1 Milestones

Each milestone ends with a technical test. No dates; the order matters more.

| # | Milestone | Exit criteria |
| --- | --- | --- |
| M0 | Bench capture rig | Two cameras, GNSS and wheel input record together for 60 minutes with under 0.1% dropped frames. Camera and GNSS timestamps agree within 5 ms. Output is a capture bundle that passes the manifest validator. The data scientist's pipeline stub reads it. |
| M1 | Rig on the tractor | Survives 20 ignition-off events and 10 engine starts with zero corrupted files. RTK fix or PPK-corrected position for at least 90% of alley length. Row-pass segmentation matches a hand log of alleys for one full block. Two-direction self-test residual under 10 cm. |
| M2 | Tree map (dormant season) | All 6 blocks mapped. Tree count within 2% of a walk count per block (the 98% target). A second mapping scan reproduces trunk positions within 0.3 m and assigns the same tree ID to at least 99% of trees. Missing-tree list checked on the ground for one block. |
| M3 | Offline fruit counting | On recorded fruit footage (citrus in winter, or archived autumn apple footage): detector meets a precision and recall target set by the data scientist on a held-out block. Two scans of the same block on the same day agree within 5%. Calibrated factor tested on held-out hand-counted trees: block-level error within 10%. |
| M4 | End to end, pilot mode | A scan goes from Start to published dashboard results and a PDF report with no manual step other than moving the SSD (or with no manual step at all on yard Wi-Fi). A reprocess with a new model creates a new result version without breaking the old one. |
| M5 | Processing on the unit | The Orin pipeline matches GPU-box results within 1% on block totals for the same recording. It keeps up live at the chosen fps with both cameras, or finishes within a set time after End on UPS power. OTA update and rollback tested on a unit in the field. Results upload over 4G. |
| M6 | Pilot season | July fruitlet scan and October pre-harvest scan of the same blocks, matched to the same tree IDs. Forecast vs weighed harvest per block reported, whatever the result. |

M0 and M1 are mostly embedded work; M2 and M3 are mostly data science work on recordings from M1. They overlap: the data scientist can start M3 on any existing fruit footage while M1 is in progress.

### 5.2 Interfaces between the two roles

The capture bundle is the contract between the embedded engineer and the data scientist. The results bundle is the contract between the data scientist and whoever builds the backend and dashboard. Both carry a `schema_version` and are checked by a small validator script that lives in the repo and runs in CI.

The full draft of both formats, with JSON Schemas, the checker script and sample folders, is in [`data-format/`](../data-format/README.md). Where it differs from the summary below, it says why.

**Capture bundle (unit output, pipeline input)**

```text
scans/<scan_id>/
  manifest.json
  rig_calibration.json            # copy of the calibration in force for this scan
  gnss/raw.ubx                    # raw observations, for PPK
  gnss/pose.parquet               # fused pose at 20-50 Hz
  sensors/wheel.parquet           # tick count, speed
  sensors/imu.parquet
  events.jsonl                    # start, end, segment boundaries, warnings
  segments/<segment_id>/
    left.svo2                     # camera on the left side of the tractor
    right.svo2
    frames.parquet                # frame index: t_ns, camera, frame_no, exposure, gain
```

`manifest.json` (abridged):

```json
{
  "schema_version": "capture/1.0",
  "scan_id": "6f1c9e2a-6a7b-4d0e-9a51-2b3c0d1e4f55",
  "unit_serial": "TRS-U001",
  "sw_version": "0.3.2",
  "farm_id": "quba-orchard",
  "block_ids": ["B03"],
  "tree_map_version": 1,
  "scan_kind": "preharvest",
  "operator": "driver-02",
  "started_at": "2027-10-04T07:12:03Z",
  "ended_at": "2027-10-04T08:01:40Z",
  "end_reason": "driver",
  "time_sync": {"source": "gnss_pps", "max_offset_ms": 1.8},
  "camera": {"model": "ZED X", "resolution": "1920x1200", "fps": 15, "codec": "h265"},
  "gnss": {"receiver": "ZED-F9R", "corrections": "ntrip:AzPOS", "fix_share": {"fixed": 0.82, "float": 0.15, "none": 0.03}},
  "segments": [
    {"segment_id": "s012", "alley": "B03-A12", "rows_seen": {"left": "B03-R12", "right": "B03-R13"},
     "direction": "N", "t_start_ns": 1791097923000000000, "t_end_ns": 1791097989000000000,
     "mean_speed_mps": 1.38, "dropped_frames": 0, "files": ["segments/s012/left.svo2", "segments/s012/right.svo2"]}
  ],
  "files_sha256": {"segments/s012/left.svo2": "…"}
}
```

`pose.parquet` columns: `t_ns, lat, lon, alt_m, easting_m, northing_m, heading_deg, speed_mps, fix_type, h_acc_m, source` (`rtk`, `ppk`, `dead_reckoning`). After PPK the unit's pose file is replaced by a corrected one with the same columns and a new `source`.

**Results bundle (pipeline output, backend input)**

```text
results/<scan_id>/<pipeline_run_id>/
  run.json                    # model_version, pipeline_version, calibration_id, tree_map_version, timings
  detections.parquet          # frame-level, for the data scientist only
  tracks.parquet              # one row per fruit or trunk track, with 3D position
  tree_counts.parquet         # one row per tree per side
  qa.parquet                  # one row per row per side
  photos/<tree_code>_<side>.jpg
```

`tree_counts.parquet` columns: `tree_code, side, observed, visible_fruit, confidence, photo_file, boxes_json`. The backend loads this into `tree_count` and computes `tree_estimate` from the active calibration, so a new calibration does not need a new pipeline run.

**Unit local API (tablet to unit, over unit Wi-Fi)**

| Call | Purpose |
| --- | --- |
| `GET /api/status` | Cameras, GNSS fix type, clock sync, storage free, current block, software version |
| `POST /api/scan/start` | Body: `scan_kind`, optional block override. Returns `scan_id` |
| `GET /api/scan/current` | Rows done, rows remaining, speed, health line |
| `POST /api/scan/end` | Ends the scan; returns summary with rows to redo |
| `GET /api/scans` | Recent scans with upload status |

**Cloud API (unit to cloud)**

| Call | Purpose |
| --- | --- |
| `POST /v1/units/{serial}/heartbeat` | Health, versions, storage, last scan |
| `GET /v1/units/{serial}/config` | Farms, block polygons, tree map, row lines, target model version |
| `POST /v1/scans` | Register a scan by `scan_id` (idempotent) with its manifest |
| Resumable upload to object storage | One file at a time, checksummed against the manifest |
| `POST /v1/scans/{id}/complete` | All files present; triggers processing (pilot mode) or loading results (production mode) |

**Dashboard API (read side)** follows the screens in section 2.4: farm summary, block map payload, tree detail, block report, scans, reports. The contractor defines it; the data scientist signs off that the numbers match the results bundle.

### 5.3 Top technical risks

| Risk | Why it matters | Mitigation |
| --- | --- | --- |
| Per-tree attribution in merged canopies at 1.6 m spacing | Fruit lands on the neighbour tree; per-tree numbers look noisy | Present block and row totals as the forecast; per-tree as indicative. Measure per-tree error separately from block bias. |
| Tree IDs drift between scans | July vs October comparison breaks; missing-tree flags go wrong | Frozen tree map, slots not trees, RTK or PPK on mapping scans, trunk-order matching, ID repeatability test in M2. |
| GNSS degraded under canopy | Wrong alley or along-row offset | F9R dead reckoning with wheel ticks, PPK after the fact, row geometry and trunk order as the final correction. |
| Lighting: low sun, backlight, dust | Missed fruit on one side of the row, different per time of day | Scan time windows (for example avoid the first and last hour of sun, or scan the sunny side at a set time), exposure limits in the capture spec, lens hoods, daily lens cleaning on the checklist. Night scanning with LED strobes is a later option that removes the problem. |
| Hidden-fruit factor does not transfer | 1.22 measured on one block or variety is wrong for another or for July | Store factor per crop, variety, scan kind and model version. Stratified hand counts with a held-out set. Recalibrate after model changes. |
| No fruit on trees in Feb to Mar | Fruit counting cannot be proven live in the MVP window | Use the window for M2 (tree mapping, best on dormant trees). Develop M3 on citrus or archived footage. |
| Power loss and ignition-off | Corrupted files, lost scans | UPS, ignition sense, short segment files, journaling file system, M1 power-cycle test. |
| Heat and vibration | Throttling, loose mounts, extrinsics drift | Shade and airflow, thermal test in the sun, vibration mounts, self-test residual logged on every scan with an alert when it grows. |
| Orin cannot keep up in production mode | Edge processing slips | Pilot mode does not depend on it. Benchmark early on recorded data. Fallbacks: lower fps, depth only in boxes, smaller model, process after End on UPS. |
| Raw video too large to move | Training data stuck on units | SSD swap in the pilot, sampled raw upload in production, yard Wi-Fi where it exists. |
| Clock sync errors | Positions shifted along the row, mismatched sides | PPS and chrony, offset logged in the manifest, two-direction self-test. |
| No backend person | Dashboard and reports lag behind the pipeline | Managed backend, a contractor working to the results contract, prototypes as the spec. |

## Where this differs from the plan

1. **Processing location.** The plan says all counting stays on the tractor. This document starts with recording on the tractor and processing off it, and moves processing to the unit once the pipeline is stable (M5). Same code in both places.
2. **One camera vs two.** The plan makes Variant A (one camera) the first pilot setup. With serpentine driving, one camera misses every other row, so full coverage needs twice the driving. Two cameras from the first unit is cheaper over a season.
3. **RTK.** The plan lists RTK base stations as not in the MVP and NTRIP only where needed. This document keeps an RTK receiver on every unit and adds raw logging for PPK, so accurate positions do not depend on 4G in the field. A farm base station is optional and cheap.
4. **Driver screen.** The plan's feature 2 shows trees counted during the scan. The current product direction is no live counts on the driver side. This document follows that, which is also what makes pilot mode possible: nothing on the tablet depends on live inference.
5. **Where detections live.** The plan's data model has `TreeObservation` in the database. This document keeps per-tree results in Postgres but frame-level detections and tracks in Parquet files, because they run to millions of rows per scan.
6. **Accuracy check.** The plan's feature 9 compares hand counts with app counts. This document adds a held-out set of hand-counted trees, a same-day repeatability test, and forecast vs weighed harvest per block as the final check.
7. **Team.** The plan assumes 2 to 3 developers. With one embedded engineer and one data scientist, the backend, dashboard and admin panel need managed services plus a contractor.
8. **Same-day results.** The plan promises results the same day. In pilot mode that only holds with fast yard Wi-Fi or a hand-carried SSD. Promise next-day in the pilot; same-day comes with M5.

## Open questions

1. Does the first unit have one camera or two? This decides driving time per scan and how the factor is calibrated.
2. What connectivity does the Quba farm actually have: 4G uplink speed in the orchard, and is there fast Wi-Fi at the yard?
3. Does farm data have to stay in Azerbaijan? This decides managed EU hosting vs self-hosting locally.
4. Is there a contractor or budget for the backend and dashboard work, or does one of the two engineers take it on part time?
5. What did the 1.22 factor come from: both sides or one side, which variety, which month, which model? It should be stored with those details or re-measured.
6. Is AzPOS NTRIP available at Quba, and at what price? If not, the F9P from the 7 Dec cart can become a farm base station.
7. Can the scan ride along on a pass the tractor already makes (mowing, for example)? Spraying passes are out because the mist ruins images. If not, each scan costs 3.5 to 4 hours of tractor and driver time on this farm, which belongs in the pilot economics.
8. Who does the hand counts, and how many trees per scan can the farm support?
9. Is there existing fruit footage (autumn apple or winter citrus) the data scientist can use for M3 before the season?
