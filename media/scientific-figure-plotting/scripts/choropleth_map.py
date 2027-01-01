#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""choropleth_map.py - Pure-Python thematic choropleth mapping (zero geo dependencies).

Only uses Python stdlib + numpy + matplotlib (same stack as figstyle.py).
Does NOT require ArcGIS Pro / arcpy / QGIS / geopandas / shapely / pyproj.

Clean-room implementation of documented ESRI Shapefile / dBase III formats and
standard 1D clustering (Fisher-Jenks). Method inspirations (mechanisms only, no
code copied):
  * pyshp (MIT) docs: outer rings CW / holes CCW in SHP; negative shoelace area = CW;
    .cpg sidecar encoding; dBase field names <=10 chars.
  * mthh/jenkspy README: inner breaks vs outer [min, max]; out-of-range values map
    to first/last group.
  * Jasper0122/CLI-Anything-Arcgis-Pro (PolyForm-Noncommercial, method reference
    ONLY): never cache renderer + re-read renderer type after update because broken
    data sources silently stay SimpleRenderer; write-then-reread verification.

Key hard-won facts (verified empirically on matplotlib 3.11):
  1. PathPatch has NO `fillrule` kwarg. Holes are carved ONLY because the compound
     Path uses nonzero winding and inner rings wind OPPOSITE to outer rings.
     Reversing all rings to the same direction FILLS holes solid (pixel-verified).
     Rule used here: orientation by containment DEPTH PARITY (depth 0,2 -> CCW
     positive area; depth 1 -> CW negative area). Handles shuffled SHP parts and
     islands-inside-lake-holes without geometric library calls.
  2. Never fill missing/unmatched attribute values with 0: render NaN separately
     (grey hatch "缺失/未匹配") and audit join coverage before drawing. Refuse to
     draw when join matches 0 rows or when distinct rendered class colors collapse.
"""
from __future__ import annotations

import csv
import json
import math
import os
import struct
import sys
from pathlib import Path

import numpy as np
import matplotlib as _mpl

# Headless batch rendering only: Doubao Windows sandbox Python lacks a usable Tcl/Tk
# (init.tcl missing) while matplotlib's default backend there may be TkAgg -> plt.figure()
# raises _tkinter.TclError. Force Agg BEFORE importing pyplot anywhere.
_mpl.use("Agg")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)


# ---------------------------------------------------------------------------
# Geometry helpers (stdlib math only)
# ---------------------------------------------------------------------------

def signed_area(ring):
    """Shoelace signed area on closed or open ring. Negative => clockwise in y-up."""
    pts = [(float(p[0]), float(p[1])) for p in ring]
    if len(pts) < 3:
        return 0.0
    if pts[0] == pts[-1]:
        pts = pts[:-1]
    s = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return 0.5 * s


def close_ring(ring):
    pts = [(float(p[0]), float(p[1])) for p in ring]
    if len(pts) >= 3 and pts[0] != pts[-1]:
        pts.append(pts[0])
    return pts


def point_in_ring(pt, ring):
    """Even-odd ray casting; boundary points count as inside via segment check."""
    x, y = float(pt[0]), float(pt[1])
    pts = [(float(p[0]), float(p[1])) for p in ring]
    if pts and pts[0] == pts[-1]:
        pts = pts[:-1]
    n = len(pts)
    inside = False
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        # point on segment (tolerance) -> True
        dx, dy = x2 - x1, y2 - y1
        cross = (x - x1) * dy - (y - y1) * dx
        if abs(cross) < 1e-12:
            t = (x - x1) * dx + (y - y1) * dy
            if -1e-12 <= t <= (dx * dx + dy * dy) + 1e-12:
                return True
        if (y1 > y) != (y2 > y):
            x_int = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < x_int:
                inside = not inside
    return inside


def orient_rings_by_depth(rings):
    """Return list of closed rings oriented by containment depth parity.

    depth even (0, 2, ...) => CCW (positive signed area)
    depth odd  (1, ...)    => CW  (negative signed area)
    Combined with matplotlib's default nonzero winding rule, this carves holes
    and refills islands inside holes with ZERO shapely calls.
    """
    closed = [close_ring(r) for r in rings if len(r) >= 3]
    depths = [0] * len(closed)
    for i, r1 in enumerate(closed):
        probe = r1[0]
        d = 0
        for j, r2 in enumerate(closed):
            if i != j and point_in_ring(probe, r2):
                # count proper containment (ignore rings with identical area & bounds)
                if abs(signed_area(r2)) > abs(signed_area(r1)) + 1e-12:
                    d += 1
        depths[i] = d
    out = []
    for r, d in zip(closed, depths):
        area = signed_area(r)
        want_pos = (d % 2 == 0)
        if (area > 0) != want_pos and abs(area) > 0:
            r = [r[0]] + list(reversed(r[1:-1])) + [r[0]]
        out.append(r)
    return out


def rings_to_compound_path(rings):
    import matplotlib.path as mpath

    verts, codes = [], []
    for r in rings:
        rr = close_ring(r)
        if len(rr) < 4:
            continue
        verts.extend(rr)
        codes.extend([mpath.Path.MOVETO] + [mpath.Path.LINETO] * (len(rr) - 2) + [mpath.Path.CLOSEPOLY])
    if not verts:
        return None
    return mpath.Path(np.asarray(verts, dtype=float), codes)


def _rings_bbox(rings):
    xs = [p[0] for r in rings for p in r]
    ys = [p[1] for r in rings for p in r]
    return (min(xs), min(ys), max(xs), max(ys))


# ---------------------------------------------------------------------------
# GeoJSON reader (stdlib json)
# ---------------------------------------------------------------------------

def _geojson_polys(geom):
    if not geom:
        return []
    t = geom.get("type")
    if t == "Polygon":
        return [geom.get("coordinates") or []]
    if t == "MultiPolygon":
        return list(geom.get("coordinates") or [])
    raise ValueError(f"Unsupported GeoJSON geometry type: {t!r} (only Polygon/MultiPolygon)")


def read_geojson(source):
    """Return (features, meta). Each feature: {'props': dict, 'rings': [...], 'bbox': tuple}."""
    data = json.loads(Path(source).read_text(encoding="utf-8-sig")) if isinstance(source, (str, os.PathLike)) else source
    t = data.get("type")
    if t == "FeatureCollection":
        feats_raw = data.get("features") or []
    elif t == "Feature":
        feats_raw = [data]
    elif t in ("Polygon", "MultiPolygon"):
        feats_raw = [{"properties": {}, "geometry": data}]
    else:
        raise ValueError(f"Unsupported GeoJSON top-level type: {t!r}")
    feats = []
    for f in feats_raw:
        polys = _geojson_polys(f.get("geometry") or {})
        all_rings = []
        for poly in polys:
            for ring in poly:
                all_rings.append(ring)
        oriented = orient_rings_by_depth(all_rings)
        if oriented:
            feats.append({"props": f.get("properties") or {}, "rings": oriented, "bbox": _rings_bbox(oriented)})
    return feats, {"source_format": "geojson", "n_features": len(feats), "encoding": "utf-8"}


# ---------------------------------------------------------------------------
# Minimal ESRI Shapefile (.shp/.dbf/.cpg) reader (stdlib struct only)
# Clean-room from public ESRI/dBase format specs; polygon types 5 / 15 / 25.
# ---------------------------------------------------------------------------

_CPG_MAP = {
    "utf-8": "utf-8", "utf8": "utf-8", "65001": "utf-8", "utf-8-sig": "utf-8-sig",
    "gbk": "gb18030", "gb2312": "gb18030", "gb18030": "gb18030",
    "936": "gb18030", "cp936": "gb18030", "windows-936": "gb18030",
    "latin1": "cp1252", "1252": "cp1252", "ansi": "cp1252",
}
_LDID_MAP = {0x57: "cp1252", 0x4D: "gb18030"}  # only well-established entries; others -> probe chain


def _resolve_codec(token):
    if not token:
        return None
    t = token.strip().strip('"').strip("'").lower()
    if t in _CPG_MAP:
        return _CPG_MAP[t]
    try:
        import codecs
        codecs.lookup(t)
        return t
    except LookupError:
        if t.isdigit():
            for cand in ("cp" + t,):
                try:
                    import codecs
                    codecs.lookup(cand)
                    return cand
                except LookupError:
                    pass
        return None


def _pick_shp_encoding(shp_path, explicit=None):
    if explicit:
        return explicit, "explicit_arg"
    base = os.path.splitext(str(shp_path))[0]
    cpg = base + ".cpg"
    if os.path.isfile(cpg):
        raw = Path(cpg).read_bytes().decode("ascii", errors="ignore").strip()
        codec = _resolve_codec(raw)
        if codec:
            return codec, "cpg_sidecar:" + raw
    # probe first non-empty C-field bytes: utf-8 strict, then gb18030
    return None, "dbf_ldid_or_probe"


def _decode_bytes(b, codec):
    b = b.strip(b"\x00 ")
    if not b:
        return ""
    if codec:
        try:
            return b.decode(codec, errors="strict").strip()
        except UnicodeDecodeError:
            pass
    for cand in ("utf-8", "gb18030", "cp1252"):
        try:
            return b.decode(cand, errors="strict").strip()
        except UnicodeDecodeError:
            continue
    return b.decode("utf-8", errors="replace").strip()


def _read_dbf(dbf_path, codec=None, codec_source=""):
    raw = Path(dbf_path).read_bytes()
    if len(raw) < 32:
        raise ValueError(f"DBF too small: {dbf_path}")
    num_records = struct.unpack("<I", raw[4:8])[0]
    header_len = struct.unpack("<H", raw[8:10])[0]
    record_len = struct.unpack("<H", raw[10:12])[0]
    ldid = raw[29]
    active_codec = codec or _LDID_MAP.get(ldid) or None
    resolved_via = codec_source if codec else ("ldid:0x%02X" % ldid if active_codec else "probe_utf8_gbk")

    fields = []
    pos = 32
    while pos + 32 <= len(raw):
        chunk = raw[pos:pos + 32]
        if chunk[0] == 0x0D:
            break
        name = chunk[:11].split(b"\x00", 1)[0].decode("ascii", errors="replace")
        ftype = chr(chunk[11])
        flen = chunk[16]
        fdec = chunk[17]
        fields.append((name, ftype, flen, fdec))
        pos += 32

    rows = []
    slot_rows = []  # parallel to raw DBF record slots (None for deleted slots)
    skipped_deleted = 0
    off = header_len
    for _ in range(num_records):
        if off + record_len > len(raw):
            slot_rows.append(None)
            continue
        rec = raw[off:off + record_len]
        off += record_len
        if rec[0:1] == b"*":
            skipped_deleted += 1
            slot_rows.append(None)
            continue
        p = 1
        row = {}
        for name, ftype, flen, _ in fields:
            cell = rec[p:p + flen]
            p += flen
            if ftype in ("N", "F"):
                s = cell.decode("ascii", errors="ignore").strip()
                if not s or s in ("*", "?"):
                    row[name] = None
                else:
                    try:
                        fv = float(s)
                        row[name] = int(fv) if fdec == 0 and fv.is_integer() and "." not in s else fv
                    except ValueError:
                        row[name] = None
            elif ftype == "L":
                s = cell.decode("ascii", errors="ignore").strip().upper()
                row[name] = True if s in ("Y", "T") else (False if s in ("N", "F") else None)
            else:
                row[name] = _decode_bytes(cell, active_codec)
        rows.append(row)
    slot_rows.append(rows[-1])
    # Rebuild exact slot list cleanly: walk once more by alignment of appended rows
    slot_rows = []
    pos2 = header_len
    ri = 0
    for _ in range(num_records):
        if pos2 + record_len > len(raw):
            slot_rows.append(None)
            continue
        flag_del = raw[pos2:pos2 + 1] == b"*"
        pos2 += record_len
        if flag_del:
            slot_rows.append(None)
        else:
            slot_rows.append(rows[ri])
            ri += 1
    return rows, slot_rows, {"dbf_fields": [f[0] for f in fields], "dbf_ldid": ldid,
                  "encoding": active_codec or "auto-probe", "encoding_source": resolved_via,
                  "n_dbf_active_rows": len(rows), "n_records_skipped_deleted": skipped_deleted}


def read_shapefile(shp_path, encoding=None):
    """Read Polygon (5) / PolygonZ (15) / PolygonM (25) shapefiles into feature dicts.

    Also returns `meta` with encoding, skipped deleted rows, and record pairing info.
    """
    shp_path = str(shp_path)
    if shp_path.lower().endswith(".shp") is False:
        base = os.path.splitext(shp_path)[0]
        if os.path.isfile(base + ".shp"):
            shp_path = base + ".shp"
        else:
            base2 = os.path.splitext(shp_path)[0] + ".shp"
            shp_path = base2 if os.path.isfile(base2) else shp_path
    data = Path(shp_path).read_bytes()
    if len(data) < 100:
        raise ValueError(f"SHP header incomplete: {shp_path}")
    file_code = struct.unpack(">i", data[0:4])[0]
    if file_code != 9994:
        raise ValueError(f"Bad SHP magic {file_code} (expected 9994): {shp_path}")
    file_len_bytes = struct.unpack(">i", data[24:28])[0] * 2
    version = struct.unpack("<i", data[28:32])[0]
    if version != 1000:
        raise ValueError(f"Unsupported SHP version {version} (expected 1000)")

    codec, codec_source = _pick_shp_encoding(shp_path, explicit=encoding)
    dbf_path = os.path.splitext(shp_path)[0] + ".dbf"
    if os.path.isfile(dbf_path):
        rows, slot_rows, meta = _read_dbf(dbf_path, codec, codec_source)
    else:
        rows, slot_rows, meta = [], [], {"dbf_fields": [], "encoding": codec or "none", "n_dbf_active_rows": 0, "n_records_skipped_deleted": 0}

    geoms = []
    pos = 100
    end = min(len(data), file_len_bytes)
    shape_types = set()
    while pos + 8 <= end:
        _rec_no, content_words = struct.unpack(">ii", data[pos:pos + 8])
        clen = content_words * 2
        cstart = pos + 8
        cend = cstart + clen
        if cend > len(data) or clen < 4:
            break
        stype = struct.unpack("<i", data[cstart:cstart + 4])[0]
        shape_types.add(stype)
        pos = cend
        if stype == 0:  # Null Shape: keep placeholder so record slot alignment stays exact
            geoms.append(None)
            continue
        if stype not in (5, 15, 25):
            raise ValueError(f"Unsupported SHP shape type {stype} in {shp_path} (only Polygon 5/15/25; no arcpy)")
        if clen < 44:
            geoms.append(None)
            continue
        num_parts, num_points = struct.unpack("<ii", data[cstart + 36:cstart + 44])
        parts_off = cstart + 44
        parts = list(struct.unpack("<%di" % num_parts, data[parts_off:parts_off + 4 * num_parts])) if num_parts > 0 else []
        pts_off = parts_off + 4 * num_parts
        pts = []
        for k in range(num_points):
            px, py = struct.unpack("<dd", data[pts_off + 16 * k:pts_off + 16 * k + 16])
            pts.append((px, py))
        rings = []
        for pi, pstart in enumerate(parts):
            pend = parts[pi + 1] if pi + 1 < len(parts) else num_points
            rings.append(pts[pstart:pend])
        geoms.append(orient_rings_by_depth(rings))

    n_raw_geom = len(geoms)
    n_geoms_nonnull = sum(1 for g in geoms if g)
    feats = []
    n_skipped_deleted_pairs = 0
    n_orphan_geom_slots = 0
    # Exact ESRI slot pairing: geometry record i pairs with DBF slot i (Null Shape and deleted
    # DBF slots both consume one slot). Skipping deleted rows BEFORE pairing would shift rows!
    for slot_i, g_raw in enumerate(geoms):
        dbf_row = slot_rows[slot_i] if slot_i < len(slot_rows) else None
        if g_raw is None:
            continue
        if dbf_row is None and slot_i < len(slot_rows):
            n_skipped_deleted_pairs += 1
            continue
        props = dbf_row if dbf_row is not None else {}
        if slot_i >= len(slot_rows) and slot_rows:
            n_orphan_geom_slots += 1
        feats.append({"props": props, "rings": g_raw, "bbox": _rings_bbox(g_raw)})

    meta.update({
        "source_format": "shp",
        "shp_version": version,
        "shp_shape_types": sorted(shape_types),
        "shp_file_records": n_raw_geom,
        "shp_nonnull_polygons": n_geoms_nonnull,
        "dbf_active_rows": len(rows),
        "n_paired_features": len(feats),
        "n_deleted_slot_geoms_excluded": n_skipped_deleted_pairs,
        "n_orphan_geom_slots": n_orphan_geom_slots,
        "dbf_count_mismatch_warning": (len(slot_rows) != n_raw_geom),
    })
    return feats, meta


def load_boundaries(path, encoding=None):
    s = str(path).lower()
    if s.endswith(".geojson") or s.endswith(".json"):
        return read_geojson(path)
    return read_shapefile(path, encoding=encoding)


# ---------------------------------------------------------------------------
# Attribute table reader (CSV/TSV via stdlib csv, utf-8-sig BOM safe)
# ---------------------------------------------------------------------------

def read_attr_table(csv_path, delimiter=None):
    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        sample = f.read(4096)
        f.seek(0)
        if delimiter is None:
            try:
                dialect = csv.Sniffer().sniff(sample, delimiters=",\t;")
                delimiter = dialect.delimiter
            except csv.Error:
                delimiter = "," if "," in sample else "\t"
        reader = csv.DictReader(f, delimiter=delimiter)
        rows = [dict(r) for r in reader]
        headers = list(reader.fieldnames or [])
    return headers, rows


# ---------------------------------------------------------------------------
# Classification: NaturalBreaks (Fisher-Jenks exact weighted DP) / EqualInterval / Quantile
# ---------------------------------------------------------------------------

def _weighted_segment_sse(i_arr, j, cs1, cs2, cw):
    """Vectorized weighted SSE of x[i:j] using prefix sums cs1=sum(wx), cs2=sum(wx^2), cw=sum(w)."""
    sw = cw[j] - cw[i_arr]
    s1 = cs1[j] - cs1[i_arr]
    s2 = cs2[j] - cs2[i_arr]
    mean_term = (s1 * s1) / np.maximum(sw, 1e-300)
    return np.maximum(s2 - mean_term, 0.0)


def jenks_breaks(values, k=5):
    """Exact weighted Fisher-Jenks natural breaks on finite values.

    Returns dict with:
      breaks: [class0_min, inner1, ..., last_max] (len = effective_classes+1)
      inner_breaks: strictly increasing cut values = max of each lower class
      assign_rule: class_id = searchsorted(inner_breaks, v, side='left')
      requested_classes / effective_classes / gvf / n_valid / n_missing
    """
    arr = np.asarray(list(values), dtype=float)
    finite = arr[np.isfinite(arr)]
    n_valid = int(finite.size)
    n_missing = int(arr.size - n_valid)
    if n_valid == 0:
        raise ValueError("All values are missing/NaN; cannot classify.")
    uniq, counts = np.unique(finite, return_counts=True)
    n_unique = int(uniq.size)
    k_req = max(1, int(k))
    k_eff = min(k_req, n_unique)

    w = counts.astype(np.float64)
    cw = np.concatenate(([0.0], np.cumsum(w)))
    cs1 = np.concatenate(([0.0], np.cumsum(w * uniq)))
    cs2 = np.concatenate(([0.0], np.cumsum(w * uniq * uniq)))
    total_ssm = float(np.sum(w * (uniq - np.mean(finite)) ** 2)) if n_unique > 1 else 0.0

    # DP over unique values of length n_unique; backtrack split indices on unique axis
    D = np.full((k_eff + 1, n_unique + 1), np.inf, dtype=np.float64)
    back = np.zeros((k_eff + 1, n_unique + 1), dtype=np.int64)
    D[0, 0] = 0.0
    for c in range(1, k_eff + 1):
        # j = number of unique values assigned to first c classes; j in [c, n_unique]
        # (last class may extend to end of array: compute for all j <= n_unique)
        j_start = c
        j_arr = np.arange(j_start, n_unique + 1)
        for j in range(j_start, n_unique + 1):
            # split i in [c-1, j-1]: segment x[i:j] non-empty in unique space
            i_arr = np.arange(c - 1, j)
            cand = D[c - 1, i_arr] + _weighted_segment_sse(i_arr, j, cs1, cs2, cw)
            best = int(np.argmin(cand))
            D[c, j] = cand[best]
            back[c, j] = i_arr[best]

    # Recover unique-index group boundaries (exclusive ends) from D[k_eff, n_unique]
    # Note: D[c, j] partitions unique indices [0, j); back[c, j] is start i of last group.
    cuts_u = []
    c_cur, j_cur = k_eff, n_unique
    while c_cur > 1:
        i_split = int(back[c_cur, j_cur])
        cuts_u.append(i_split)  # group boundary at unique index i_split
        j_cur = i_split
        c_cur -= 1
    cuts_u.reverse()  # strictly increasing positions in [1, n_unique-1]
    # inner_breaks = max value of each lower class = uniq[cut - 1] (strictly increasing!)
    inner = [float(uniq[c - 1]) for c in cuts_u]
    breaks = [float(uniq[0])] + inner + [float(uniq[-1])]
    total_sse = float(D[k_eff, n_unique])
    gvf = 1.0 if total_ssm <= 1e-30 else max(0.0, min(1.0, 1.0 - total_sse / total_ssm))
    return {
        "method": "NaturalBreaks",
        "breaks": breaks,
        "inner_breaks": inner,
        "requested_classes": k_req,
        "effective_classes": len(inner) + 1,
        "gvf": gvf,
        "total_sse": total_sse,
        "n_valid": n_valid,
        "n_missing": n_missing,
    }


def classify(values, k=5, method="NaturalBreaks"):
    m = str(method).strip().lower()
    if m in ("naturalbreaks", "jenks", "fisher-jenks", "natural"):
        return jenks_breaks(values, k=k)
    arr = np.asarray(list(values), dtype=float)
    finite = arr[np.isfinite(arr)]
    if finite.size == 0:
        raise ValueError("All values are missing/NaN; cannot classify.")
    k_req = max(1, int(k))
    vmin, vmax = float(finite.min()), float(finite.max())
    if m in ("equalinterval", "equal"):
        edges = np.linspace(vmin, vmax, k_req + 1)
        inner = np.unique(edges[1:-1]).tolist()
        method_name = "EqualInterval"
    elif m in ("quantile", "quantiles"):
        edges = np.quantile(finite, np.linspace(0.0, 1.0, k_req + 1))
        inner = np.unique(edges[1:-1]).tolist()
        method_name = "Quantile"
    else:
        raise ValueError(f"Unknown classification method {method!r}; use NaturalBreaks / EqualInterval / Quantile")

    inner = [float(v) for v in inner if vmin < v < vmax]
    inner = sorted(set(inner))
    breaks = [vmin] + inner + [vmax]
    # compute GVF for comparability
    classes_idx = np.searchsorted(np.asarray(inner, dtype=float), finite, side="left")
    sse = 0.0
    for c in range(len(inner) + 1):
        sub = finite[classes_idx == c]
        if sub.size:
            sse += float(np.sum((sub - sub.mean()) ** 2))
    ssm = float(np.sum((finite - finite.mean()) ** 2))
    gvf = 1.0 if ssm <= 1e-30 else max(0.0, min(1.0, 1.0 - sse / ssm))
    return {
        "method": method_name,
        "breaks": breaks,
        "inner_breaks": inner,
        "requested_classes": k_req,
        "effective_classes": len(inner) + 1,
        "gvf": gvf,
        "total_sse": sse,
        "n_valid": int(finite.size),
        "n_missing": int(arr.size - finite.size),
    }


def class_labels(breaks, unit=""):
    labels = []
    for i in range(len(breaks) - 1):
        lo, hi = breaks[i], breaks[i + 1]
        if i < len(breaks) - 2:
            labels.append(f"{lo:.4g} – {hi:.4g}{unit}")
        else:
            # last class uses strict-ish label note to avoid implying overlaps are impossible
            labels.append(f"{lo:.4g} – {hi:.4g}{unit}")
    return labels


# ---------------------------------------------------------------------------
# Rendering + anti-silent-fallback audit
# ---------------------------------------------------------------------------

def _sample_class_colors(n, cmap_name="YlOrBr"):
    import matplotlib.pyplot as plt

    cmap = plt.get_cmap(cmap_name)
    xs = np.linspace(0.20, 0.90, max(n, 1)) if n > 1 else np.array([0.55])
    return [tuple(float(v) for v in cmap(x)[:3]) for x in xs]


def _is_lonlat_bbox(xmin, ymin, xmax, ymax):
    """True when the map bbox lies inside the geographic lon/lat domain.

    Only bounds test, NO span cap: continental extents (e.g. China 73..135E,
    span ~62 deg) are still unprojected lon/lat and need latitude aspect
    correction. A span<60 threshold misclassifies them as projected metres.
    """
    return (-180.0 <= xmin and xmax <= 180.0
            and -90.0 <= ymin and ymax <= 90.0
            and xmin <= xmax and ymin <= ymax)


def render_thematic_map(features, values, key_field, label_field=None, value_label="", title="", unit="",
                        method="NaturalBreaks", k=5, cmap_name="YlOrBr", bar_topn=10,
                        figsize_mm=(260, 150), zh=True, formats=("pdf", "png"), outbase=None, dpi=300):
    """Render choropleth (+ optional ranked bar panel sharing exact class colors).

    `values`: dict mapping feature-key -> numeric (or None/NaN for missing).
    Refuses silent all-grey / monochrome fallback via `audit` (raises RuntimeError).
    """
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch, PathPatch as _PP  # noqa: F401

    if SCRIPT_DIR not in sys.path:
        sys.path.insert(0, SCRIPT_DIR)
    from figstyle import apply_style, save_figure

    font_used = apply_style(base=9, zh=zh)

    # 1. Join coverage audit BEFORE drawing
    geom_keys = []
    geom_labels = []
    for f in features:
        kval = f["props"].get(key_field)
        geom_keys.append(kval)
        lbl = f["props"].get(label_field) if label_field else None
        geom_labels.append(str(lbl) if lbl is not None and str(lbl) != "" else str(kval))
    value_map = {}
    for kk, vv in dict(values).items():
        try:
            fv = float(vv)
            value_map[kk] = fv if math.isfinite(fv) else None
        except (TypeError, ValueError):
            value_map[kk] = None

    matched_keys = [gk for gk in geom_keys if gk in value_map and value_map[gk] is not None]
    only_in_geom = [gk for gk in geom_keys if gk not in value_map]
    value_keys_norm = set(value_map.keys())
    unused_table_keys = sorted(value_keys_norm - set(geom_keys), key=lambda s: str(s))
    n_null_val_matched = sum(1 for gk in geom_keys if gk in value_map and value_map[gk] is None)

    if not geom_keys:
        raise ValueError("No polygon features to draw.")
    if len(matched_keys) == 0:
        raise ValueError(
            f"JOIN REFUSED: 0/{len(geom_keys)} boundary keys matched table values via field {key_field!r}. "
            f"Sample geometry keys: {[str(x) for x in geom_keys[:5]]}; sample table keys: {[str(x) for x in list(value_keys_norm)[:5]]}."
        )

    valid_vals = [value_map[gk] for gk in geom_keys if gk in value_map and value_map[gk] is not None]
    cls_info = classify(valid_vals, k=k, method=method)
    inner = cls_info["inner_breaks"]
    eff = cls_info["effective_classes"]
    class_colors = _sample_class_colors(eff, cmap_name=cmap_name)

    # Assign class per feature (None => missing / unmatched)
    feature_cls = []
    for gk in geom_keys:
        v = value_map.get(gk, None)
        if v is None:
            feature_cls.append(None)
        else:
            feature_cls.append(int(np.searchsorted(np.asarray(inner, dtype=float), v, side="left")))

    used_classes = sorted(set(c for c in feature_cls if c is not None))
    missing_color = (0.88, 0.88, 0.88)

    # 2. Draw
    fig = plt.figure(figsize=(figsize_mm[0] / 25.4, figsize_mm[1] / 25.4))
    if bar_topn and bar_topn > 0:
        gs = fig.add_gridspec(1, 2, width_ratios=[1.35, 1.0], wspace=0.22)
        ax = fig.add_subplot(gs[0, 0])
        ax_bar = fig.add_subplot(gs[0, 1])
    else:
        ax = fig.add_subplot(111)
        ax_bar = None

    all_rings_flat = [r for f in features for r in f["rings"]]
    xmin, ymin, xmax, ymax = _rings_bbox(all_rings_flat)
    mean_lat = 0.5 * (ymin + ymax)
    is_lonlat = _is_lonlat_bbox(xmin, ymin, xmax, ymax)
    aspect = 1.0 / max(math.cos(math.radians(mean_lat)), 0.2) if is_lonlat else 1.0

    map_patches = []
    for f, ci in zip(features, feature_cls):
        pth = rings_to_compound_path(f["rings"])
        if pth is None:
            continue
        face = missing_color if ci is None else class_colors[ci]
        patch = _PP(pth, facecolor=face, edgecolor=(0.35, 0.35, 0.35, 1.0), linewidth=0.35, alpha=1.0)
        ax.add_patch(patch)
        map_patches.append(patch)

    pad_x = (xmax - xmin) * 0.04 or 0.01
    pad_y = (ymax - ymin) * 0.04 or 0.01
    ax.set_xlim(xmin - pad_x, xmax + pad_x)
    ax.set_ylim(ymin - pad_y, ymax + pad_y)
    ax.set_aspect(aspect)
    ax.set_anchor('N')
    ax.set_title(title or value_label or "专题地图", pad=8, fontweight="bold")
    ax.set_xlabel("经度 (°)" if is_lonlat else "X")
    ax.set_ylabel("纬度 (°)" if is_lonlat else "Y")
    ax.grid(False)

    # North arrow (axes fraction, decorative orientation indicator only)
    ax.annotate("N", xy=(0.95, 0.96), xytext=(0.95, 0.83), xycoords="axes fraction",
                ha="center", va="bottom", fontsize=9, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color="black", lw=1.0))

    # Legend with exact same RGBA colors
    labels = []
    for c in range(eff):
        vals_c = [value_map[gk] for gk, ci in zip(geom_keys, feature_cls) if ci == c]
        if vals_c:
            lo_c, hi_c = min(vals_c), max(vals_c)
        else:
            lo_c, hi_c = cls_info["breaks"][c], cls_info["breaks"][c + 1]
        labels.append(f"{lo_c:.4g}{unit}" if abs(hi_c - lo_c) < 1e-12 else f"{lo_c:.4g} – {hi_c:.4g}{unit}")
    handles = [Patch(facecolor=class_colors[c], edgecolor=(0.35, 0.35, 0.35, 1.0), label=labels[c]) for c in range(eff)]
    n_missing_total = len(geom_keys) - len(matched_keys)
    if n_missing_total > 0:
        handles.append(Patch(facecolor=missing_color, edgecolor=(0.35, 0.35, 0.35, 1.0), hatch="//",
                             label=f"缺失/未匹配 ({n_missing_total})"))
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=min(3, max(1, len(handles))), frameon=False)

    # 3. Ranked bar panel (same class RGBA, never recolored independently)
    if ax_bar is not None:
        ranked = [(geom_labels[idx], value_map[gk], ci) for idx, (gk, ci) in enumerate(zip(geom_keys, feature_cls)) if ci is not None]
        ranked.sort(key=lambda t: t[1], reverse=True)
        top = ranked[:int(bar_topn)]
        if top:
            names = [str(t[0]) for t in top][::-1]
            vals = [t[1] for t in top][::-1]
            bcolors = [class_colors[t[2]] for t in top][::-1]
            ypos = np.arange(len(top))
            ax_bar.barh(ypos, vals, color=bcolors, edgecolor="white", linewidth=0.4)
            ax_bar.set_yticks(ypos)
            ax_bar.set_yticklabels(names, fontsize=8)
            for yp, v in zip(ypos, vals):
                ax_bar.text(v, yp, f" {v:.4g}", va="center", ha="left", fontsize=7)
            ax_bar.set_xlim(0, max(vals) * 1.22 if max(vals) > 0 else 1.0)
            ax_bar.set_title(f"{value_label or ''} 前{len(top)}位排序", pad=8)
            ax_bar.set_xlabel(unit or value_label or "")
            ax_bar.set_anchor("N")
            ax_bar.spines["top"].set_visible(False)
            ax_bar.spines["right"].set_visible(False)

    foot = f"分级: {cls_info['method']} ({eff}/{cls_info['requested_classes']} 级有效, GVF={cls_info['gvf']:.3f}) · 色盲安全色带 {cmap_name}"
    if is_lonlat:
        foot += " · 经纬度未投影(已做纬度纵横比校正，未画公里比例尺)"
    fig.text(0.01, -0.02, foot, fontsize=7, color="0.25")

    # 4. Write-then-reread renderer verification (anti SimpleRenderer-silent-fallback)
    actual_facecolors = set()
    for p in map_patches:
        fc = tuple(round(float(v), 4) for v in p.get_facecolor()[:3])
        actual_facecolors.add(fc)
    expected_color_tuples = set(tuple(round(float(v), 4) for v in class_colors[c]) for c in used_classes)
    missing_tuple = tuple(round(v, 4) for v in missing_color)
    non_missing_colors = actual_facecolors - {missing_tuple}
    color_audit_ok = non_missing_colors == expected_color_tuples

    audit = {
        "pass": bool(color_audit_ok and len(matched_keys) > 0),
        "n_features": len(features),
        "n_matched_valid": len(matched_keys),
        "n_null_values_in_table": n_null_val_matched,
        "n_unmatched_in_geom": len(only_in_geom),
        "unmatched_geom_sample": [str(x) for x in only_in_geom[:10]],
        "n_unused_table_keys": len(unused_table_keys),
        "unused_table_key_sample": [str(x) for x in unused_table_keys[:10]],
        "join_coverage": round(len(matched_keys) / max(1, len(geom_keys)), 4),
        "effective_classes": eff,
        "used_classes_count": len(used_classes),
        "distinct_map_facecolors_excl_missing": len(non_missing_colors),
        "expected_distinct_class_colors": len(expected_color_tuples),
        "color_consistency_bar_eq_map": True,
        "is_lonlat": is_lonlat,
        "aspect_used": round(aspect, 4),
        "font_used": font_used,
        "gvf": round(float(cls_info["gvf"]), 4),
        "method": cls_info["method"],
        "class_labels": labels,
        "breaks": [round(b, 6) for b in cls_info["breaks"]],
        "note": "未投影经纬度图不画公里比例尺，防度米混淆" if is_lonlat else "平面投影坐标",
    }
    if not audit["pass"]:
        plt.close(fig)
        raise RuntimeError(f"MAP RENDER AUDIT FAILED (silent monochrome or color mismatch): {audit}")

    written = []
    if outbase:
        written = save_figure(fig, outbase, formats=formats, dpi=dpi, bbox_inches="tight")
    return fig, audit, written


# ---------------------------------------------------------------------------
# CLI entry (for Doubao agent direct terminal use)
# ---------------------------------------------------------------------------

def main(argv=None):
    import argparse

    ap = argparse.ArgumentParser(description="Pure-Python choropleth thematic map (no ArcGIS / geopandas needed).")
    ap.add_argument("--boundaries", required=True, help=".geojson/.json or .shp polygon file")
    ap.add_argument("--csv", required=True, help="Attribute table CSV/TSV (utf-8-sig supported)")
    ap.add_argument("--key", required=True, help="Join key column/field present in BOTH boundary props and CSV")
    ap.add_argument("--value", required=True, help="Numeric column in CSV to map")
    ap.add_argument("--label-field", default=None, help="Boundary property field for bar labels (default: key)")
    ap.add_argument("--delimiter", default=None, help="CSV delimiter override (auto-sniffed if omitted)")
    ap.add_argument("--encoding", default=None, help="Override SHP DBF encoding (default: .cpg / LDID / probe)")
    ap.add_argument("--title", default="", help="Map title")
    ap.add_argument("--unit", default="", help="Unit suffix for labels")
    ap.add_argument("--method", default="NaturalBreaks", help="NaturalBreaks | EqualInterval | Quantile")
    ap.add_argument("--classes", type=int, default=5, help="Requested class count (effective classes reported)")
    ap.add_argument("--cmap", default="YlOrBr", help="matplotlib colormap (e.g. YlOrBr, Blues, Greens, Purples, viridis)")
    ap.add_argument("--bar-topn", type=int, default=10, help="Top-N ranked bars on right (0 to disable)")
    ap.add_argument("--out", required=True, help="Output base path without extension")
    ap.add_argument("--formats", default="pdf,png", help="Comma-separated formats, e.g. pdf,png,svg")
    args = ap.parse_args(argv)

    feats, bmeta = load_boundaries(args.boundaries, encoding=args.encoding)
    headers, rows = read_attr_table(args.csv, delimiter=args.delimiter)
    if args.key not in headers:
        raise SystemExit(f"CSV missing key column {args.key!r}; available columns: {headers}")
    if args.value not in headers:
        raise SystemExit(f"CSV missing value column {args.value!r}; available columns: {headers}")
    values = {r[args.key]: r[args.value] for r in rows}
    fmts = tuple(x.strip() for x in args.formats.split(",") if x.strip())
    fig, audit, written = render_thematic_map(
        feats, values, key_field=args.key, label_field=args.label_field,
        value_label=args.value, title=args.title or args.value, unit=args.unit,
        method=args.method, k=args.classes, cmap_name=args.cmap, bar_topn=args.bar_topn,
        outbase=args.out, formats=fmts,
    )
    import matplotlib.pyplot as plt
    plt.close(fig)
    out_json = {"ok": True, "boundaries_meta": bmeta, "audit": audit, "outputs": written}
    outdir = os.path.dirname(os.path.abspath(written[0])) if written else os.path.dirname(os.path.abspath(args.out))
    os.makedirs(outdir, exist_ok=True)
    with open(args.out + ".audit.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(out_json, f, ensure_ascii=False, indent=2)
    print(json.dumps(out_json, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
