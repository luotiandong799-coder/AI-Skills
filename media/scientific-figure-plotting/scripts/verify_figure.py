#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_figure.py - read-back gate for exported scientific figures.

Usage:
    python verify_figure.py <outbase | file ...> [--min-text N] [--json]

What it checks (stdlib + Pillow only):
  * file exists and is non-empty
  * PNG / TIF: pixel size, DPI metadata, physical width in mm (warns if DPI < 200)
  * PDF: header, MediaBox width in mm, count of /Font objects, count of images
           (warns if no fonts -> text was outlined or empty)
  * SVG: width/height/viewBox, <text> count, near-duplicate text anchor points
           (possible label collision, warning only)
  * cross-format width consistency (PDF vs PNG) when both are present

Exit code 0 = no hard failure (warnings allowed); 1 = hard failure.
This script never edits the figure; it only reads files.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

EXTS = (".pdf", ".svg", ".png", ".tif", ".tiff")


def _mm(pt):
    return pt / 72.0 * 25.4


def _parse_svg_len(s):
    """Return length in mm from a CSS/SVG length string, or None."""
    if not s:
        return None
    m = re.match(r"^\s*([0-9.]+)\s*(mm|cm|in|pt|px)?", str(s))
    if not m:
        return None
    v = float(m.group(1))
    u = m.group(2) or "px"
    if u == "mm":
        return v
    if u == "cm":
        return v * 10
    if u == "in":
        return v * 25.4
    if u == "pt":
        return _mm(v)
    return v / 96.0 * 25.4  # px @ 96 dpi


def _check_raster(path, warnings):
    from PIL import Image
    info = {"file": str(path), "size_bytes": path.stat().st_size}
    with Image.open(path) as im:
        im.load()
        info["format"] = im.format
        info["px"] = list(im.size)
        dpi = im.info.get("dpi")
        if dpi:
            try:
                dpi_x = float(dpi[0]); dpi_y = float(dpi[1])
            except Exception:
                dpi_x = dpi_y = None
        else:
            dpi_x = dpi_y = None
        info["dpi"] = [round(dpi_x, 1), round(dpi_y, 1)] if dpi_x else None
        if dpi_x:
            info["width_mm"] = round(im.size[0] / dpi_x * 25.4, 1)
            info["height_mm"] = round(im.size[1] / dpi_y * 25.4, 1)
            if dpi_x < 200:
                warnings.append("%s: DPI %.0f < 200 (print quality may be too low)" % (path.name, dpi_x))
        else:
            warnings.append("%s: no DPI metadata" % path.name)
        if getattr(im, "n_frames", 1) > 1:
            warnings.append("%s: multi-page TIFF (%d frames)" % (path.name, im.n_frames))
    return info


def _check_pdf(path, warnings):
    data = path.read_bytes()
    info = {"file": str(path), "size_bytes": len(data)}
    if not data[:5] == b"%PDF-":
        return info, "not a PDF (missing %PDF header)"
    info["fonts"] = len(re.findall(rb"/Type\s*/Font\b", data))
    info["images"] = len(re.findall(rb"/Subtype\s*/Image\b", data))
    m = re.search(rb"/MediaBox\s*\[\s*(-?[0-9.]+)\s+(-?[0-9.]+)\s+(-?[0-9.]+)\s+(-?[0-9.]+)\s*\]", data)
    if m:
        w = float(m.group(3)) - float(m.group(1))
        h = float(m.group(4)) - float(m.group(2))
        info["width_mm"] = round(_mm(w), 1)
        info["height_mm"] = round(_mm(h), 1)
    else:
        warnings.append("%s: MediaBox not found in plain text (compressed PDF?)" % path.name)
    if info["fonts"] == 0:
        warnings.append("%s: 0 /Font objects - text may be outlined or absent" % path.name)
    return info, None


def _check_svg(path, warnings):
    txt = path.read_text(encoding="utf-8", errors="replace")
    info = {"file": str(path), "size_bytes": path.stat().st_size}
    m = re.search(r"<svg[^>]*>", txt)
    tag = m.group(0) if m else ""
    wm = re.search(r'\bwidth="([^"]+)"', tag)
    hm = re.search(r'\bheight="([^"]+)"', tag)
    if wm:
        w = _parse_svg_len(wm.group(1))
        if w:
            info["width_mm"] = round(w, 1)
    if hm:
        h = _parse_svg_len(hm.group(1))
        if h:
            info["height_mm"] = round(h, 1)
    texts = re.findall(r"<text\b([^>]*)>", txt)
    info["text_elements"] = len(texts)
    anchors = []
    for attrs in texts:
        xm = re.search(r'\bx="(-?[0-9.]+)', attrs)
        ym = re.search(r'\by="(-?[0-9.]+)', attrs)
        if xm and ym:
            anchors.append((float(xm.group(1)), float(ym.group(1))))
    close = 0
    example = None
    for i in range(len(anchors)):
        for j in range(i + 1, len(anchors)):
            dx = abs(anchors[i][0] - anchors[j][0])
            dy = abs(anchors[i][1] - anchors[j][1])
            if dx < 2.0 and dy < 2.0:
                close += 1
                if example is None:
                    example = (anchors[i], anchors[j])
    info["overlap_candidates"] = close
    if close:
        warnings.append("%s: %d near-duplicate text anchor pair(s), e.g. %s - inspect visually for label collision"
                        % (path.name, close, example))
    return info


def _resolve_targets(args):
    files = []
    for a in args:
        p = Path(a)
        if p.is_file() and p.suffix.lower() in EXTS:
            files.append(p)
            continue
        base = p.with_suffix("") if p.suffix.lower() in EXTS else p
        found = [base.with_suffix(e) for e in EXTS if base.with_suffix(e).exists()]
        if not found and p.is_file():
            found = [p]
        if not found:
            files.append(Path(str(base) + ".MISSING"))
        else:
            files.extend(found)
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description="Read-back verification for exported figures")
    ap.add_argument("targets", nargs="+", help="output base name or figure files")
    ap.add_argument("--min-text", type=int, default=0,
                    help="require at least N text elements (SVG <text> count, or PDF /Font > 0)")
    ap.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = ap.parse_args(argv)

    targets = _resolve_targets(args.targets)
    report = []
    warnings = []
    failures = []
    for p in targets:
        if not p.exists():
            failures.append("%s: file missing" % p)
            continue
        if p.stat().st_size == 0:
            failures.append("%s: empty file" % p.name)
            continue
        ext = p.suffix.lower()
        try:
            if ext in (".png", ".tif", ".tiff"):
                report.append(_check_raster(p, warnings))
            elif ext == ".pdf":
                info, err = _check_pdf(p, warnings)
                report.append(info)
                if err:
                    failures.append("%s: %s" % (p.name, err))
            elif ext == ".svg":
                report.append(_check_svg(p, warnings))
            else:
                failures.append("%s: unsupported format" % p.name)
        except Exception as exc:  # noqa: BLE001
            failures.append("%s: cannot read (%s)" % (p.name, exc))

    # cross-format width check
    widths = {Path(r["file"]).suffix.lower(): r.get("width_mm") for r in report if r.get("width_mm")}
    if ".pdf" in widths and ".png" in widths and widths[".pdf"] and widths[".png"]:
        diff = abs(widths[".pdf"] - widths[".png"]) / max(widths[".pdf"], 1e-9) * 100
        if diff > 8:
            warnings.append("PDF vs PNG width differs by %.1f%% (pdf %.1f mm, png %.1f mm)" % (diff, widths[".pdf"], widths[".png"]))

    # minimum text gate
    if args.min_text > 0:
        svg_text = sum(r.get("text_elements", 0) for r in report if Path(r["file"]).suffix.lower() == ".svg")
        pdf_fonts = sum(r.get("fonts", 0) for r in report if Path(r["file"]).suffix.lower() == ".pdf")
        if report and not (svg_text >= args.min_text or pdf_fonts > 0):
            failures.append("text gate: expected >= %d SVG <text> elements or PDF fonts, got svg_text=%d pdf_fonts=%d"
                            % (args.min_text, svg_text, pdf_fonts))

    if args.json:
        print(json.dumps({"files": report, "warnings": warnings, "failures": failures}, ensure_ascii=False, indent=2))
    else:
        for r in report:
            name = Path(r["file"]).name
            bits = []
            if "px" in r:
                bits.append("%dx%d px" % tuple(r["px"]))
            if r.get("dpi"):
                bits.append("%g dpi" % r["dpi"][0])
            if r.get("width_mm"):
                bits.append("%.1f x %.1f mm" % (r["width_mm"], r.get("height_mm") or 0.0))
            if "fonts" in r:
                bits.append("%d font objs, %d images" % (r["fonts"], r.get("images", 0)))
            if "text_elements" in r:
                bits.append("%d <text>, %d overlap-candidate pairs" % (r["text_elements"], r.get("overlap_candidates", 0)))
            bits.append("%.1f KB" % (r["size_bytes"] / 1024.0))
            print("[OK]   %-28s %s" % (name, " | ".join(bits)))
        for w in warnings:
            print("[WARN] " + w)
        for f in failures:
            print("[FAIL] " + f)
        print("RESULT: %s (%d file(s), %d warning(s), %d failure(s))" %
              ("FAIL" if failures else "PASS", len(report), len(warnings), len(failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())