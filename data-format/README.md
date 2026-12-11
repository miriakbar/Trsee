# Trsee data format

Draft for review, 11 Dec 2026. Nothing here is used by the other parts yet.

Trsee moves data in two steps, and each step has a fixed format so the parts can be built separately:

1. **Scan folder**: what the tractor unit records in one session (camera video, frame times, position track, optional wheel-speed readings). Written up in [capture-format.md](capture-format.md).
2. **Results folder**: what the analysis hands to the cloud and the dashboard (the tree map with stable tree IDs, counts per tree and per block, the forecast, model version). Written up in [results-format.md](results-format.md).

These two documents are the place to start. They grow out of section 5.2 of [docs/architecture.md](../docs/architecture.md); where they differ from it, they say so and why.

## What's here

| Path | What it is |
| --- | --- |
| `capture-format.md`, `results-format.md` | the formats in plain English |
| `schemas/capture/`, `schemas/results/` | the exact rules as JSON Schema files, one per file in the folders |
| `check.py` | checks a scan folder or results folder and prints every problem in plain words |
| `trsee_format/` | the checker's code |
| `samples/` | small made-up folders for block B03 at Quba: good ones and deliberately broken ones |
| `tests/` | tests for the checker, run on the samples |
| `tools/make_samples.py` | rebuilds `samples/` |

## Checking a folder

You need Python 3.9 or later and one package, pyarrow, for the table files:

```bash
python3 -m pip install pyarrow
python3 check.py samples/capture/quba-b03-valid
python3 check.py samples/results/broken-totals
```

A good folder ends with `Result: OK.` A broken one lists each problem, for example:

```text
Checking results folder: samples/results/broken-totals
  ERROR  block_summary.json > blocks[0].visible_fruit: says 4920, but tree_map.json and tree_counts.parquet give 4910
Result: NOT OK. 1 problem to fix.
```

`--json` prints the same as JSON for other programs. The exit code is 0 when everything is OK (warnings allowed) and 1 when something must be fixed, so the tractor unit can run it before upload and the cloud before loading.

## The samples

Scan folders (`samples/capture/`), three passes along rows 11 to 14 of block B03:

- `quba-b03-valid`: a normal scan with both cameras and the wheel sensor
- `quba-b03-no-wheel-sensor`: the same without wheel-speed data, which is allowed
- `quba-b03-recovered-after-power-cut`: the engine stopped in the third pass; the unit closed the scan on restart
- `broken-bad-manifest`, `broken-checksum`, `broken-missing-video`, `broken-pose-time`, `broken-still-recording`: one fault each

Results folders (`samples/results/`):

- `quba-b03-preharvest`: an October count with two missing trees and one replanted tree
- `broken-unknown-tree`, `broken-totals`, `broken-photos`: one fault each

The video and GPS log files in the samples are tiny stand-ins, not real recordings.

## Tests

```bash
python3 -m unittest discover -s tests
```

If the `jsonschema` package is installed, the tests also check that every sample gives the same answer with it as with the checker's own small validator.

## Changing the format

Change the document, the schema and the checker together, rebuild the samples with `python3 tools/make_samples.py`, and run the tests. Raise the version (`capture/1.0`, `results/1.0`) when an older reader could no longer read the folder.
