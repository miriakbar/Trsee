"""Check a results folder (results bundle) from the analysis. See results-format.md."""

import json
from pathlib import Path

from .common import Report, all_files, read_json, read_table

ROUNDING = 0.051  # visible_per_tree is rounded to 1 decimal


def check_results(folder):
    folder = Path(folder)
    r = Report(folder, "results")
    if not folder.is_dir():
        r.error(str(folder), "folder not found")
        return r

    run = read_json(r, folder, "run.json")
    tmap = read_json(r, folder, "tree_map.json")
    if run is not None:
        r.schema_errors("run.json", "results/run", run)
    if tmap is not None:
        r.schema_errors("tree_map.json", "results/tree_map", tmap)
    if run is None or tmap is None or r.errors:
        return r

    if not run["privacy"]["faces_blurred"]:
        r.error("run.json", "faces must be blurred before tree photos reach the dashboard",
                "privacy.faces_blurred")
    if run["status"] != "complete":
        r.error("run.json", "this run failed; it must not be loaded for the dashboard", "status")

    trees, rows = _check_tree_map(r, run, tmap)
    mapping = run["scan_kind"] == "mapping"
    if mapping and run["calibration"] is not None:
        r.warn("run.json", "a mapping scan does not use a calibration", "calibration")
    if not mapping and run["calibration"] is None:
        r.error("run.json", "a counting scan needs the calibration it used", "calibration")

    counts = _check_counts(r, folder, run, trees, mapping)
    qa = _check_qa(r, folder, run, rows)
    summary = read_json(r, folder, "block_summary.json")
    if summary is not None:
        r.schema_errors("block_summary.json", "results/block_summary", summary)
        if not r.errors and counts is not None and qa is not None:
            _check_summary(r, run, summary, trees, rows, counts, qa)
    return r


def _check_tree_map(r, run, tmap):
    """Returns (trees by id, rows by id) for the blocks in this run."""
    f = "tree_map.json"
    if tmap["version"] != run["tree_map_version"]:
        r.error(f, f"is version {tmap['version']}, but run.json says the run used version "
                f"{run['tree_map_version']}", "version")
    if tmap["farm"]["farm_id"] != run["farm_id"]:
        r.error(f, f"is for farm '{tmap['farm']['farm_id']}', but the run is for "
                f"'{run['farm_id']}'", "farm.farm_id")
    if tmap["frozen_at"] is None and run["scan_kind"] != "mapping":
        r.error(f, "a counting scan must be matched to a frozen (checked) tree map", "frozen_at")

    trees, rows, blocks = {}, {}, set()
    for bi, block in enumerate(tmap["blocks"]):
        bw = f"blocks[{bi}]"
        bid = block["block_id"]
        if bid in blocks:
            r.error(f, f"block {bid} appears twice", bw)
        blocks.add(bid)
        if bid != f"B{block['number']:02d}":
            r.error(f, f"block_id should be B{block['number']:02d} for block number "
                    f"{block['number']}", f"{bw}.block_id")
        poly = block["polygon"]
        if poly[0] != poly[-1]:
            r.error(f, "outline should end on its first point", f"{bw}.polygon")
        for ri, row in enumerate(block["rows"]):
            rw = f"{bw}.rows[{ri}]"
            rid = row["row_id"]
            if rid != f"{bid}-R{row['number']:02d}":
                r.error(f, f"row_id should be {bid}-R{row['number']:02d}", f"{rw}.row_id")
            if rid in rows:
                r.error(f, f"row {rid} appears twice", rw)
            rows[rid] = {"block": bid, "trees": []}
            last_index = 0
            for ti, tree in enumerate(row["trees"]):
                tw = f"{rw}.trees[{ti}]"
                tid = tree["tree_id"]
                if tid != f"{rid}-T{tree['index']:03d}":
                    r.error(f, f"tree_id should be {rid}-T{tree['index']:03d}", f"{tw}.tree_id")
                if tid in trees:
                    r.error(f, f"tree {tid} appears twice: tree IDs must be unique", tw)
                if tree["index"] <= last_index:
                    r.error(f, "trees should be listed in order of index", f"{tw}.index")
                last_index = tree["index"]
                trees[tid] = {"block": bid, "row": rid, "status": tree["status"]}
                rows[rid]["trees"].append(tid)
    for bid in run["block_ids"]:
        if bid not in blocks:
            r.error(f, f"has no block {bid}, which run.json lists", "blocks")
    keep = set(run["block_ids"])
    return ({k: v for k, v in trees.items() if v["block"] in keep},
            {k: v for k, v in rows.items() if v["block"] in keep})


def _check_counts(r, folder, run, trees, mapping):
    rel = "tree_counts.parquet"
    if not (folder / rel).is_file():
        if mapping:
            return {}
        r.error(rel, "file is missing")
        return None
    data = read_table(r, folder, [rel], "results/tree_counts")
    if data is None:
        return None
    counts = {}
    seen_photos = set()
    unknown = []
    for i, row in enumerate(data):
        where = f"row {i + 1}"
        key = (row.get("tree_id"), row.get("side"))
        if key in counts:
            r.error(rel, f"tree {key[0]} {key[1]} face appears twice", where)
        counts[key] = row
        tree = trees.get(row.get("tree_id"))
        if tree is None:
            unknown.append(row.get("tree_id"))
            continue
        if tree["status"] == "missing" and (row.get("visible_fruit") or 0) > 0:
            r.error(rel, f"tree {key[0]} is a missing slot in the tree map but has fruit", where)
        photo = row.get("photo_file")
        if photo:
            seen_photos.add(photo)
            if not (folder / photo).is_file():
                r.error(rel, f"photo {photo} is missing", where)
            expected = f"photos/{key[0]}_{key[1]}.jpg"
            if photo != expected:
                r.error(rel, f"photo should be named {expected}", where)
        boxes = row.get("boxes_json")
        if boxes is not None:
            try:
                parsed = json.loads(boxes)
                ok = isinstance(parsed, list) and all(
                    isinstance(b, list) and len(b) == 5 for b in parsed)
            except json.JSONDecodeError:
                ok = False
            if not ok:
                r.error(rel, "boxes_json should be a JSON list of [x, y, width, height, score]",
                        where)
            elif photo is None and parsed:
                r.error(rel, "has detection boxes but no photo to draw them on", where)
    if unknown:
        shown = ", ".join(str(u) for u in unknown[:5])
        more = f" and {len(unknown) - 5} more" if len(unknown) > 5 else ""
        rows_word = "row names a tree that is" if len(unknown) == 1 else "rows name trees that are"
        r.error(rel, f"{len(unknown)} {rows_word} not in the tree map for this "
                f"run's blocks: {shown}{more}")
    counted = {t for t, _ in counts}
    not_counted = [t for t in trees if t not in counted]
    if not_counted:
        r.warn(rel, f"{len(not_counted)} tree slot(s) have no rows at all, for example "
               f"{not_counted[0]} (expected a row per face, with observed false if not seen)")
    for photo in all_files(folder / "photos") if (folder / "photos").is_dir() else []:
        if f"photos/{photo}" not in seen_photos:
            r.warn(f"photos/{photo}", "photo is not used by any row")
    return counts


def _check_qa(r, folder, run, rows):
    rel = "qa.parquet"
    if not (folder / rel).is_file():
        r.error(rel, "file is missing")
        return None
    data = read_table(r, folder, [rel], "results/qa")
    if data is None:
        return None
    qa = {}
    for i, row in enumerate(data):
        key = (row.get("row_id"), row.get("side"))
        if key in qa:
            r.error(rel, f"row {key[0]} {key[1]} face appears twice", f"row {i + 1}")
        if key[0] not in rows:
            r.error(rel, f"row {key[0]} is not in the tree map for this run's blocks",
                    f"row {i + 1}")
        qa[key] = row
    checked = {k[0] for k in qa}
    for rid in rows:
        if rid not in checked:
            r.warn(rel, f"row {rid} has no quality check")
    return qa


def _totals(tree_ids, trees, by_tree):
    """by_tree: {tree_id: {side: count row}}"""
    slots = len(tree_ids)
    missing = sum(1 for t in tree_ids if trees[t]["status"] == "missing")
    observed = 0
    fruit = 0
    for t in tree_ids:
        if trees[t]["status"] == "missing":
            continue
        faces = [c for c in by_tree.get(t, {}).values() if c.get("observed")]
        if faces:
            observed += 1
            fruit += sum(c.get("visible_fruit") or 0 for c in faces)
    per = round(fruit / observed, 1) if observed else None
    return {"tree_slots": slots, "trees_missing": missing, "trees_observed": observed,
            "visible_fruit": fruit, "visible_per_tree": per}


def _compare(r, where, stated, actual):
    for key, want in actual.items():
        got = stated[key]
        if key == "visible_per_tree":
            same = (got is None and want is None) or (
                got is not None and want is not None and abs(got - want) <= ROUNDING)
        else:
            same = got == want
        if not same:
            r.error("block_summary.json", f"says {got}, but tree_map.json and "
                    f"tree_counts.parquet give {want}", f"{where}.{key}")


def _check_summary(r, run, summary, trees, rows, counts, qa):
    f = "block_summary.json"
    if summary["run_id"] != run["run_id"]:
        r.error(f, "run_id does not match run.json", "run_id")
    listed = [b["block_id"] for b in summary["blocks"]]
    if sorted(listed) != sorted(run["block_ids"]):
        r.error(f, f"lists blocks {', '.join(listed)}, but run.json lists "
                f"{', '.join(run['block_ids'])}", "blocks")
    # index counts by tree once, so the totals stay quick on a full farm
    by_tree = {}
    for (tid, side), c in counts.items():
        by_tree.setdefault(tid, {})[side] = c
    qa_by_row = {}
    for (qr, _), q in qa.items():
        qa_by_row.setdefault(qr, []).append(q)

    for bi, block in enumerate(summary["blocks"]):
        bw = f"blocks[{bi}]"
        bid = block["block_id"]
        block_rows = [rid for rid, row in rows.items() if row["block"] == bid]
        block_trees = [t for rid in block_rows for t in rows[rid]["trees"]]
        _compare(r, bw, block, _totals(block_trees, trees, by_tree))
        listed_rows = [row["row_id"] for row in block["rows"]]
        if sorted(listed_rows) != sorted(block_rows):
            r.error(f, "rows listed do not match the tree map's rows for this block",
                    f"{bw}.rows")
        for ri, row in enumerate(block["rows"]):
            rid = row["row_id"]
            if rid not in rows:
                continue
            rw = f"{bw}.rows[{ri}]"
            tids = rows[rid]["trees"]
            _compare(r, rw, row, _totals(tids, trees, by_tree))
            faces = qa_by_row.get(rid, [])
            passed = bool(faces) and all(q.get("passed") for q in faces)
            if row["qa_passed"] != passed:
                r.error(f, f"says {row['qa_passed']}, but qa.parquet gives {passed}",
                        f"{rw}.qa_passed")
        _check_estimate(r, run, block, bw)


def _check_estimate(r, run, block, bw):
    f = "block_summary.json"
    est = block["estimate"]
    where = f"{bw}.estimate"
    if run["scan_kind"] in ("mapping", "test"):
        if est is not None:
            r.warn(f, f"a {run['scan_kind']} scan should not give a forecast", where)
        return
    if est is None:
        r.warn(f, "no forecast for this block", where)
        return
    cal = run["calibration"]
    if cal and abs(est["k"] - cal["k"]) > 1e-9:
        r.error(f, f"uses factor {est['k']}, but run.json's calibration is {cal['k']}",
                f"{where}.k")
    if run["scan_kind"] == "preharvest" and est["keep_rate"] != 1:
        r.error(f, "keep_rate should be 1 for an October (preharvest) scan", f"{where}.keep_rate")
    fruit = round(block["visible_fruit"] * est["k"] * est["keep_rate"])
    if abs(est["fruit"] - fruit) > max(1, 0.005 * fruit):
        r.error(f, f"fruit should be visible_fruit x k x keep_rate = {fruit}", f"{where}.fruit")
    tonnes = est["fruit"] * est["fruit_weight_g"] / 1e6
    if abs(est["tonnes"] - tonnes) > max(0.01, 0.005 * tonnes):
        r.error(f, f"tonnes should be fruit x fruit_weight_g / 1,000,000 = {tonnes:.2f}",
                f"{where}.tonnes")
    if not est["tonnes_low"] <= est["tonnes"] <= est["tonnes_high"]:
        r.error(f, "tonnes should lie between tonnes_low and tonnes_high", where)
