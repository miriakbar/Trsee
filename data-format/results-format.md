# Results format: from the analysis to the cloud and dashboard

Version `results/1.0`. Draft for review, 11 Dec 2026.

This is what the analysis hands over after working through a scan. The cloud loads it into the database, and the web dashboard, phone app and PDF and Excel reports read from there. It is the written-down version of the "results bundle" in `docs/architecture.md` section 5.2. The machine-checkable rules are in `schemas/results/`; `check.py` checks a results folder against them.

## One scan, many runs

The same scan can be analysed more than once, for example after a better model comes out. Each time is a **run** with its own `run_id`, and the old runs stay for comparison. The dashboard shows the newest complete run.

## Folder layout

```text
<run_id>/
  run.json                which scan, which model, which factor
  tree_map.json           farm, blocks, rows and every tree slot with its ID and position
  tree_counts.parquet     one row per tree per canopy face
  qa.parquet              one quality check per row per face
  block_summary.json      totals per block and per row, and the forecast
  photos/B03-R12-T001_west.jpg   best photo of each tree face (optional)
```

## run.json

Which scan this is (`scan_id`, farm, blocks, scan kind, date), which tree map version the trees were matched to, `model_version` (for example `apple-fruit-trunk@0.4.0`), `pipeline_version`, and the **calibration**: the hidden-fruit factor `k` (1.22 in the prototype), its likely range, how many hand-counted trees it came from, and what it was measured on (variety, July or October, model version). The factor only holds for that combination, so it is stored with it. A mapping scan has no calibration.

`status` is `complete` or `failed`; only complete runs go to the dashboard. `privacy.faces_blurred` must be true, because photos are shown to farm owners.

## tree_map.json: stable tree IDs

Every count, every July against October comparison and every missing-tree flag hangs off the tree ID, for example `B03-R12-T047`: block 3, row 12, tree 47. The tree map lists:

- **the farm**: ID, name, country, time zone, the metric grid used (`EPSG:32639`), and a small shift for the satellite picture so it lines up with measured trees;
- **each block**: `B03`, crop, variety, planting year, row and tree spacing, which corner row 1 and tree 1 start from, and its outline;
- **each row**: `B03-R12` and its line;
- **each tree slot**: `B03-R12-T047`, its position (latitude and longitude, plus easting and northing in metres) and status: `ok`, `missing` (an empty slot, which goes on the replant list), `dead` or `replanted`.

A slot keeps its ID for good. A replanted tree fills its old slot and the row is never renumbered. A mapping scan makes a new version of the map; each counting run includes a copy of the version it was matched to, so a results folder can be checked on its own.

## tree_counts.parquet: counts per tree

One row per tree slot per canopy face:

| Column | Meaning |
| --- | --- |
| `tree_id` | `B03-R12-T047` |
| `side` | the face of the canopy, by compass: `west` or `east` in Quba's north-south rows (`north` and `south` exist for other farms) |
| `observed` | false if that face was not driven past or failed its quality check |
| `visible_fruit` | fruit seen on that face; `null` (never 0) when not observed |
| `confidence` | 0 to 1 |
| `photo_file`, `boxes_json` | best photo of the face and the detection boxes on it, so the dashboard can draw and hide them |
| `height_m`, `canopy_width_m` | optional, as shown in the dashboard's tree panel |

**A tree's visible fruit is the sum of its faces.** Some fruit is seen from both alleys; for now the hidden-fruit factor covers that overlap as well as the fruit nobody can see, as `docs/architecture.md` describes. The factor must therefore be measured the same way (`method: both_sides`).

## qa.parquet: quality per row face

One row per row and face: whether it passed, the share of trees seen, the share of the pass with a good position fix, speed and exposure checks, and short issue codes like `not_driven`, `too_fast` or `backlit`. Faces that fail are listed for a re-drive, and the map greys out their trees instead of showing low counts.

## block_summary.json: what the dashboard shows

For each block, and each row inside it: tree slots, missing trees, trees seen, visible fruit, and visible fruit per tree. For each block also the forecast:

- `fruit` = visible fruit × factor `k` × keep rate
- `tonnes` = fruit × fruit weight in grams / 1,000,000
- `tonnes_low` and `tonnes_high` from the factor's range and the fruit weight range

The keep rate is the share of July fruitlets expected to reach harvest (0.74 in the prototype); it is 1 for an October scan. Fruit weight is editable by the owner, so the cloud can work the forecast out again when it changes.

The checker works every total out again from `tree_map.json` and `tree_counts.parquet` and refuses a summary that doesn't match, so the screen and the reports always agree with the counts.

## How the dashboard screens map onto this

| Screen | Reads |
| --- | --- |
| Overview, block cards | `block_summary.json` |
| Map, one dot per tree | `tree_map.json` positions and status, `tree_counts.parquet` |
| Tree panel | `tree_counts.parquet` (each face, photo, boxes, height, canopy) |
| Blocks and row chart | `block_summary.json` rows |
| Replant list | trees with status `missing` in `tree_map.json` |
| Scans list | `run.json`, plus `qa.parquet` for rows to re-drive |
| July against October | two runs matched to the same tree map version, joined on `tree_id` |

## Personal data

The results hold no names. The owner's contact details and the team list stay in the cloud's farm settings, apart from scan and results data. Photos are only allowed once faces are blurred.
