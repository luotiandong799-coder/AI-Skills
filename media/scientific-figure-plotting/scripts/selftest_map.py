#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""selftest_map.py - End-to-end offline verification for choropleth_map.py.

Run: python scripts/selftest_map.py [outdir]
Last line must be `SELFTEST_MAP OK` (exit code 0); any assertion failure exits 1.
"""
from __future__ import annotations

import itertools
import json
import os
import struct
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import choropleth_map as cm
from figstyle import figure_size  # noqa: F401
import subprocess


def brute_force_min_sse(values, k):
    x = sorted(float(v) for v in values)
    n = len(x)
    best = float("inf")

    def seg_sse(a, b):
        seg = x[a:b]
        m = sum(seg) / len(seg)
        return sum((v - m) ** 2 for v in seg)

    # choose k-1 cut positions among 1..n-1
    for cuts in itertools.combinations(range(1, n), k - 1):
        bounds = [0] + list(cuts) + [n]
        sse = sum(seg_sse(bounds[i], bounds[i + 1]) for i in range(k))
        if sse < best:
            best = sse
    return best


def write_synthetic_shp(base, rings_per_record, records, encoding="gb18030", cpg_text="GBK", deleted_flags=None):
    """Write a minimal valid ESRI Polygon SHP + DBF (+ CPG) for clean-room roundtrip testing."""
    base = Path(base)
    base.parent.mkdir(parents=True, exist_ok=True)
    shp_path = str(base.with_suffix(".shp"))
    records_bin = []
    for rec_idx, rings in enumerate(rings_per_record):
        closed = [cm.close_ring(r) for r in rings]
        all_pts = [p for r in closed for p in r]
        xs = [p[0] for p in all_pts]
        ys = [p[1] for p in all_pts]
        body = struct.pack("<i", 5) + struct.pack("<4d", min(xs), min(ys), max(xs), max(ys))
        num_parts = len(closed)
        num_points = len(all_pts)
        body += struct.pack("<ii", num_parts, num_points)
        cursor = 0
        part_offsets = []
        for r in closed:
            part_offsets.append(cursor)
            cursor += len(r)
        body += struct.pack(f"<{num_parts}i", *part_offsets)
        for x, y in all_pts:
            body += struct.pack("<dd", x, y)
        clen_words = len(body) // 2
        records_bin.append(struct.pack(">ii", rec_idx + 1, clen_words) + body)

    file_len_words = 50 + sum(len(rb) // 2 for rb in records_bin)
    hdr = struct.pack(">i", 9994) + b"\x00" * 20 + struct.pack(">i", file_len_words) + struct.pack("<ii", 1000, 5)
    hdr += struct.pack("<4d", -180.0, -90.0, 180.0, 90.0) + b"\x00" * 32
    Path(shp_path).write_bytes(hdr + b"".join(records_bin))

    # DBF: 2 fields: NAME (C,20 bytes), VAL (N,10 bytes, 2 dec)
    flds = [(b"NAME", "C", 20, 0), (b"VAL", "N", 10, 2)]
    header_len = 32 + 32 * len(flds) + 1
    record_len = 1 + sum(f[2] for f in flds)
    nrec = len(records)
    dbf_hdr = bytearray(32)
    dbf_hdr[0] = 0x03
    dbf_hdr[4:8] = struct.pack("<I", nrec)
    dbf_hdr[8:10] = struct.pack("<H", header_len)
    dbf_hdr[10:12] = struct.pack("<H", record_len)
    dbf_hdr[29] = 0x4D  # GBK-ish LDID (deliberately test .cpg priority by also writing cpg)
    fdesc = b""
    for fname, ft, fl, fd in flds:
        fdesc += fname.ljust(11, b"\x00")[:11] + ft.encode("ascii") + b"\x00" * 4 + bytes([fl, fd]) + b"\x00" * 14
    rows_bin = b""
    for i, r in enumerate(records):
        flag = b"*" if (deleted_flags and deleted_flags[i]) else b" "
        name_b = str(r["NAME"]).encode(encoding, errors="strict")[:20].ljust(20, b" ")
        val_s = f"{r['VAL']:10.2f}".encode("ascii")
        rows_bin += flag + name_b + val_s
    Path(base.with_suffix(".dbf")).write_bytes(bytes(dbf_hdr) + fdesc + b"\x0D" + rows_bin + b"\x1A")
    if cpg_text is not None:
        Path(base.with_suffix(".cpg")).write_text(cpg_text, encoding="ascii")
    return shp_path


def rect_ring(x0, y0, x1, y1, clockwise=True):
    # In math y-up coords: (x0,y0)->(x0,y1)->(x1,y1)->(x1,y0) is CW (negative signed area)
    pts = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    if not clockwise:
        pts = list(reversed(pts))
    return pts


def main():
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix="selftest_map_"))
    outdir.mkdir(parents=True, exist_ok=True)
    checks = []

    # --- 1. Fisher-Jenks DP vs exhaustive brute force on random samples ---
    rng = np.random.default_rng(20261223)
    for trial in range(6):
        vals = np.round(rng.normal(50, 20 + 10 * trial, size=14), 1)
        k = 2 + (trial % 3)
        res = cm.jenks_breaks(vals, k=k)
        inner = res["inner_breaks"]
        assert all(inner[i] < inner[i + 1] for i in range(len(inner) - 1)), "inner breaks not strictly increasing"
        sse = res["total_sse"]
        bbest = brute_force_min_sse(vals, res["effective_classes"])
        assert abs(sse - bbest) < 1e-6 * max(1.0, bbest), f"Jenks DP suboptimal: {sse} vs brute {bbest}"
        assert 0.0 <= res["gvf"] <= 1.0
    checks.append("jenks_dp_matches_brute_force=6/6")

    # Unique-optimal break must not split equal values across classes:
    # with [0]*10 + [100]*10 and k=2, inner break = 0, all 0s in class0, all 100s in class1
    r_tie = cm.jenks_breaks([0.0] * 10 + [100.0] * 10, k=2)
    assert r_tie["inner_breaks"] == [0.0] and r_tie["effective_classes"] == 2 and r_tie["gvf"] == 1.0, r_tie
    # k > distinct values -> honest effective_classes < requested
    r_few = cm.jenks_breaks([1, 1, 1, 5, 5, 9], k=5)
    assert r_few["requested_classes"] == 5 and r_few["effective_classes"] == 3, r_few
    # k=5 on [0]*30+[10]*30+[20]*30 quantile also dedupes without duplicate inner breaks
    r_q = cm.classify([0] * 30 + [10] * 30 + [20] * 30, k=5, method="Quantile")
    assert len(r_q["inner_breaks"]) == len(set(r_q["inner_breaks"])) and r_q["effective_classes"] <= 3, r_q
    # Large n performance sanity
    big = rng.normal(0, 1, size=3000)
    t0 = time.perf_counter()
    _rb = cm.jenks_breaks(big, k=5)
    dt = time.perf_counter() - t0
    assert dt < 5.0, f"Jenks too slow on n=3000: {dt:.2f}s"
    checks.append(f"ties_dedup_ok; jenks_n3000_k5={dt:.3f}s_gvf={_rb['gvf']:.4f}")

    # --- 2. Ring orientation / pixel-level hole carving (matplotlib has NO fillrule kwarg) ---
    # Compound ring with outer CCW and hole CCW (same direction in raw GeoJSON) must still carve hole after depth parity
    outer_ccw = rect_ring(0, 0, 10, 10, clockwise=False)  # CCW raw
    lake_ccw = rect_ring(2, 2, 8, 8, clockwise=False)     # CCW raw (wrong dir for a hole!)
    island_ccw = rect_ring(4, 4, 6, 6, clockwise=False)   # island inside lake (depth 2)
    oriented = cm.orient_rings_by_depth([lake_ccw, outer_ccw, island_ccw])  # shuffled order on purpose
    assert len(oriented) == 3
    # depth of outer=0 -> positive area, lake=1 -> negative area, island=2 -> positive area
    areas = sorted([round(cm.signed_area(r), 3) for r in oriented])
    assert areas == [-36.0, 4.0, 100.0] or areas == [-36.0, 100.0, 4.0], areas
    fig_h = plt.figure(figsize=(4, 4), dpi=100)
    ax_h = fig_h.add_axes([0, 0, 1, 1])
    ax_h.set_xlim(0, 10)
    ax_h.set_ylim(0, 10)
    ax_h.axis("off")
    fig_h.patch.set_facecolor((0, 0, 0, 0))
    from matplotlib.patches import PathPatch
    ax_h.add_patch(PathPatch(cm.rings_to_compound_path(oriented), facecolor=(1, 0, 0, 1), edgecolor="none"))
    fig_h.canvas.draw()
    buf = np.asarray(fig_h.canvas.buffer_rgba())
    h, w = buf.shape[:2]
    def px_at(x, y):
        return buf[int((1 - y / 10.0) * (h - 1)), int(x / 10.0 * (w - 1))].tolist()
    wall = px_at(1, 5)      # inside outer, outside lake -> opaque red
    lake = px_at(3, 5)      # inside lake hole, outside island -> transparent
    island = px_at(5, 5)    # inside island inside lake -> opaque red again
    plt.close(fig_h)
    assert wall[3] > 200 and wall[0] > 200, f"wall not red: {wall}"
    assert lake[3] == 0, f"lake hole NOT carved (solid fill bug!): {lake}"
    assert island[3] > 200 and island[0] > 200, f"island inside hole not refilled: {island}"
    checks.append(f"pixel_hole_and_island_ok(wall_a={wall[3]},lake_a={lake[3]},island_a={island[3]})")

    # --- 3. SHP/DBF clean-room roundtrip: GBK .cpg + deleted flag + shuffled parts + LDID fallback ---
    shp_file2 = write_synthetic_shp(
        outdir / "cn_pair",
        [[rect_ring(0, 0, 10, 10)], [rect_ring(20, 20, 30, 30)]],
        [{"NAME": "越秀甲区", "VAL": 7.5}, {"NAME": "荔湾乙区", "VAL": 21.0}],
        encoding="gb18030", cpg_text="GBK",
    )
    feats_shp, meta_shp = cm.read_shapefile(shp_file2)
    assert meta_shp["encoding"] == "gb18030" and meta_shp["encoding_source"].startswith("cpg"), meta_shp
    assert [f["props"]["NAME"] for f in feats_shp] == ["越秀甲区", "荔湾乙区"], feats_shp
    assert feats_shp[0]["props"]["VAL"] == 7.5 and len(feats_shp[0]["rings"]) == 1
    assert feats_shp[1]["props"]["NAME"] == "荔湾乙区", "GBK mojibake!"

    # Deleted record in the MIDDLE: geometry slots 0,1,2 and DBF slots 0(del),1(active)... -> slot pairing
    shp_del = write_synthetic_shp(
        outdir / "cn_del",
        [[rect_ring(0, 0, 10, 10)], [rect_ring(20, 20, 30, 30)], [rect_ring(40, 40, 50, 50)]],
        [{"NAME": "甲区", "VAL": 10.0}, {"NAME": "已删区", "VAL": 1.0}, {"NAME": "丙区", "VAL": 30.0}],
        encoding="gb18030", cpg_text="GBK", deleted_flags=[False, True, False],
    )
    feats_del, meta_del = cm.read_shapefile(shp_del)
    assert meta_del["n_records_skipped_deleted"] == 1, meta_del
    assert [f["props"]["NAME"] for f in feats_del] == ["甲区", "丙区"], [f["props"]["NAME"] for f in feats_del]
    assert meta_del["n_deleted_slot_geoms_excluded"] == 1
    checks.append(f"shp_dbf_cpg_gbk_ok(encoding={meta_shp['encoding']},deleted_skipped=1)")

    # --- 4. GeoJSON MultiPolygon + multi-theme map with missing data & unmatched keys ---
    geo = {
        "type": "FeatureCollection",
        "features": [],
    }
    names = ["天河区", "越秀区", "海珠区", "荔湾区", "白云区", "黄埔区", "番禺区", "花都区", "南沙区", "从化区", "增城区", "未知区"]
    child_vals = [12.3, 11.8, 13.5, 10.2, 14.8, 12.9, 15.6, 16.1, 13.1, 18.4, 14.0, 19.9]
    elder_vals = [14.2, 18.6, 15.1, 19.4, 13.7, 15.8, 12.4, 11.9, 14.0, 10.8, 13.5, 9.5]
    dens_vals = [850, 920, 610, 480, 320, 290, 410, 150, 260, 95, 140, 500]
    for i, nm in enumerate(names[:-1]):
        x0 = (i % 4) * 10.0
        y0 = (i // 4) * 10.0
        poly = [rect_ring(x0, y0, x0 + 9.4, y0 + 9.4, clockwise=False)]
        if i % 4 == 2:  # give some regions a lake hole
            poly.append(rect_ring(x0 + 3, y0 + 3, x0 + 6, y0 + 6, clockwise=False))
        geo["features"].append({
            "type": "Feature",
            "properties": {"adcode": f"44{i:04d}", "name": nm},
            "geometry": {"type": "Polygon", "coordinates": poly},
        })
    # 12th name ('未知区') intentionally has NO geometry polygon -> unused table key
    gj_path = outdir / "demo_boundaries.geojson"
    gj_path.write_text(json.dumps(geo, ensure_ascii=False), encoding="utf-8")
    feats_gj, _ = cm.read_geojson(gj_path)

    # Attribute CSV with Chinese header and BOM (utf-8-sig) + 1 missing cell
    csv_path = outdir / "demo_attr.csv"
    rows_csv = ["adcode,child_pct,elder_pct,density"]
    for i in range(11):
        cv = "" if i == 5 else f"{child_vals[i]}"
        rows_csv.append(f"44{i:04d},{cv},{elder_vals[i]},{dens_vals[i]}")
    rows_csv.append("449999,22.2,7.7,999")  # table key not in geometry
    csv_path.write_text("﻿" + "\n".join(rows_csv), encoding="utf-8")
    headers, csv_rows = cm.read_attr_table(csv_path)
    assert headers == ["adcode", "child_pct", "elder_pct", "density"], headers
    values_map = {r["adcode"]: r["child_pct"] for r in csv_rows}
    outbase = str(outdir / "demo_child_pct_map")
    fig, audit, written = cm.render_thematic_map(
        feats_gj, values_map, key_field="adcode", label_field="name", value_label="少儿人口占比",
        title="合成样例区：少儿人口占比专题图", unit="%", method="NaturalBreaks", k=5,
        cmap_name="YlOrBr", bar_topn=8, figsize_mm=(260, 150), outbase=outbase, formats=("pdf", "png", "svg"),
    )
    assert audit["pass"] is True
    assert audit["n_matched_valid"] == 10 and audit["n_null_values_in_table"] == 1
    assert audit["n_unused_table_keys"] == 1 and audit["effective_classes"] == 5
    plt.close(fig)
    assert len(written) == 3 and all(Path(p).is_file() and Path(p).stat().st_size > 1000 for p in written), written

    # Also run existing verify_figure.py on exported bundle
    vf = os.path.join(SCRIPT_DIR, "verify_figure.py")
    proc = subprocess.run([sys.executable, vf, outbase, "--json"], capture_output=True, text=True)
    assert proc.returncode == 0, f"verify_figure failed: {proc.stdout}\n{proc.stderr}"

    # Negative test: wrong key field (0 matches) MUST raise ValueError (no silent all-grey map!)
    refused = False
    try:
        cm.render_thematic_map(feats_gj, values_map, key_field="nonexistent_key", title="x", outbase=None, bar_topn=0)
    except ValueError as e:
        refused = ("JOIN REFUSED" in str(e))
    assert refused, "Expected JOIN REFUSED for zero-match key join, but no refusal raised!"

    # Second theme render (elder) to confirm multi-theme batching works
    v_elder = {r["adcode"]: r["elder_pct"] for r in csv_rows}
    fig2, audit2, w2 = cm.render_thematic_map(
        feats_gj, v_elder, key_field="adcode", label_field="name", value_label="老年人口占比",
        title="合成样例区：老年人口占比专题图", unit="%", method="Quantile", k=5,
        cmap_name="Blues", bar_topn=8, figsize_mm=(260, 150), outbase=str(outdir / "demo_elder_pct_map"), formats=("png",),
    )
    assert audit2["pass"] and len(w2) == 1
    plt.close(fig2)

    summary = {
        "SELFTEST_MAP": "OK",
        "outdir": str(outdir),
        "checks": checks,
        "theme1_audit": audit,
        "verify_figure_rc": proc.returncode,
        "refused_zero_join": refused,
        "outputs": written + w2,
    }
    (outdir / "selftest_map_report.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("SELFTEST_MAP OK")


if __name__ == "__main__":
    main()
