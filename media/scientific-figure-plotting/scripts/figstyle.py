# -*- coding: utf-8 -*-
"""figstyle.py - journal-style matplotlib helpers for the scientific-figure-plotting skill.

Only depends on the Python standard library + numpy + matplotlib + Pillow
(the stack that already ships with the local agent Python). No pandas / scipy / seaborn.

Typical use inside a plotting script:
    import sys
    sys.path.insert(0, r"D:\\<...>\\media\\scientific-figure-plotting\\scripts")
    from figstyle import apply_style, palette, read_table, figure_size, label_panels, save_figure

    apply_style(zh=False)                       # 8-9 pt, inward ticks, editable PDF text
    headers, data = read_table("data.csv")      # CSV / TSV / TXT / XLSX (read-only)
    fig, ax = plt.subplots(figsize=figure_size(89, 65))
    ax.plot(data[:, 0], data[:, 1], color=palette("okabe-ito")[0])
    save_figure(fig, "out/fig1", formats=("pdf", "png", "svg"), dpi=300)
"""
from __future__ import annotations

import csv
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ---------------------------------------------------------------------------
# Palettes (public colour-vision-deficiency-safe reference sets)
# ---------------------------------------------------------------------------
OKABE_ITO = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#D55E00", "#56B4E9", "#F0E442", "#000000"]
TOL_BRIGHT = ["#4477AA", "#EE6677", "#228833", "#CCBB44", "#66CCEE", "#AA3377", "#BBBBBB"]
TOL_MUTED = ["#332288", "#88CCEE", "#44AA99", "#117733", "#999933", "#DDCC77", "#CC6677", "#882255", "#AA4499", "#DDDDDD"]
GRAYSCALE = ["#111111", "#444444", "#777777", "#AAAAAA", "#CCCCCC"]

PALETTES = {
    "okabe-ito": OKABE_ITO,
    "okabe_ito": OKABE_ITO,
    "okabeito": OKABE_ITO,
    "tol-bright": TOL_BRIGHT,
    "tol_bright": TOL_BRIGHT,
    "tol-muted": TOL_MUTED,
    "tol_muted": TOL_MUTED,
    "grayscale": GRAYSCALE,
    "grey": GRAYSCALE,
    "gray": GRAYSCALE,
}

# Continuous colour maps are matplotlib built-ins; these are recommended picks.
RECOMMENDED_CMAPS = ("viridis", "cividis", "Blues", "RdBu_r", "coolwarm", "magma")


def palette(name="okabe-ito", n=None):
    """Return a list of hex colours. `n` > palette length raises (use a colormap instead)."""
    key = str(name).strip().lower().replace(" ", "-")
    if key not in PALETTES:
        raise KeyError("unknown palette %r; choose one of %s" % (name, sorted(set(PALETTES))))
    colors = list(PALETTES[key])
    if n is None:
        return colors
    n = int(n)
    if n <= 0:
        return []
    if n > len(colors):
        raise ValueError(
            "palette %r has only %d colours; for %d categories use a continuous colormap "
            "(e.g. plt.get_cmap('viridis')) or group categories" % (name, len(colors), n)
        )
    return colors[:n]


# ---------------------------------------------------------------------------
# Style
# ---------------------------------------------------------------------------
def _installed_families():
    try:
        return {f.name for f in font_manager.fontManager.ttflist}
    except Exception:
        return set()


def apply_style(base=9, zh=False, font=None, tick_in=True):
    """Apply publication-style rcParams. Returns the font family actually selected."""
    installed = _installed_families()
    if font:
        candidates = [font]
    elif zh:
        candidates = ["Microsoft YaHei", "SimHei", "SimSun", "Noto Sans CJK SC", "WenQuanYi Zen Hei", "Arial", "DejaVu Sans"]
    else:
        candidates = ["Arial", "Helvetica", "Liberation Sans", "DejaVu Sans"]
    usable = [f for f in candidates if (not installed) or (f in installed)]
    if not usable:
        usable = ["DejaVu Sans"]
    chosen = usable[0]

    sans = usable + [f for f in ["DejaVu Sans"] if f not in usable]
    rc = {
        "font.family": "sans-serif",
        "font.sans-serif": sans,
        "mathtext.fontset": "dejavusans",
        "axes.unicode_minus": False,
        "font.size": base,
        "axes.titlesize": base,
        "axes.labelsize": base,
        "xtick.labelsize": base - 1,
        "ytick.labelsize": base - 1,
        "legend.fontsize": base - 1,
        "figure.titlesize": base + 1,
        "axes.linewidth": 0.8,
        "axes.labelpad": 3.0,
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "xtick.minor.width": 0.6,
        "ytick.minor.width": 0.6,
        "xtick.major.size": 3.2,
        "ytick.major.size": 3.2,
        "xtick.minor.size": 1.8,
        "ytick.minor.size": 1.8,
        "xtick.direction": "in" if tick_in else "out",
        "ytick.direction": "in" if tick_in else "out",
        "xtick.top": bool(tick_in),
        "ytick.right": bool(tick_in),
        "lines.linewidth": 1.3,
        "lines.markersize": 4.0,
        "patch.linewidth": 0.8,
        "errorbar.capsize": 2.5,
        "legend.frameon": False,
        "legend.handlelength": 1.8,
        "legend.borderaxespad": 0.3,
        "axes.spines.top": True,
        "axes.spines.right": True,
        "figure.dpi": 120,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
        "pdf.fonttype": 42,   # embed TrueType -> text stays selectable/editable in Illustrator
        "ps.fonttype": 42,
        "svg.fonttype": "none",  # keep <text> in SVG (editable, smaller file)
    }
    mpl.rcParams.update(rc)
    return chosen


def clean_axes(ax, spines=("top", "right"), grid=False):
    """Optional light cleanup: hide spines, frame-less legend, optional light grid."""
    for s in spines:
        if s in ax.spines:
            ax.spines[s].set_visible(False)
    if ax.get_legend() is not None:
        ax.get_legend().set_frame_on(False)
    if grid:
        ax.grid(True, color="#DDDDDD", linewidth=0.5)
        ax.set_axisbelow(True)
    return ax


# ---------------------------------------------------------------------------
# Sizes / layout
# ---------------------------------------------------------------------------
def mm_to_inch(mm):
    return float(mm) / 25.4


def figure_size(width_mm=89.0, height_mm=None, ratio=0.75):
    """Return a matplotlib figsize tuple in inches from millimetres.

    Typical journal widths: single column 85-90 mm, 1.5 column ~120 mm, double column 180-190 mm.
    """
    if height_mm is None:
        height_mm = float(width_mm) * float(ratio)
    return (mm_to_inch(width_mm), mm_to_inch(height_mm))


def label_panels(fig, axes=None, labels=None, x=-0.14, y=1.04, fontsize=10, weight="bold"):
    """Add a / b / c panel labels in axes-fraction coordinates (left of each top-left)."""
    if axes is None:
        axes = [a for a in fig.axes if a.get_label() != "<colorbar>"]
    elif not isinstance(axes, (list, tuple, np.ndarray)):
        axes = [axes]
    if labels is None:
        labels = [chr(ord("A") + i) for i in range(len(axes))]
    for ax, lab in zip(axes, labels):
        ax.text(x, y, str(lab), transform=ax.transAxes, fontsize=fontsize, fontweight=weight,
                ha="left", va="bottom", clip_on=False)
    return fig


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------
_KNOWN_EXTS = (".pdf", ".png", ".svg", ".tif", ".tiff", ".jpg", ".jpeg", ".eps")


def save_figure(fig, outbase, formats=("pdf", "png"), dpi=300, transparent=False,
                pad_inches=0.02, bbox_inches="tight"):
    """Save a figure to <outbase>.<fmt> for each format; returns the list of written paths.

    bbox_inches="tight" trims white margins (exact width differs from figsize); pass
    bbox_inches=None together with fig.subplots_adjust(...) if you need exact journal width.
    """
    base = Path(outbase)
    if base.suffix.lower() in _KNOWN_EXTS:
        base = base.with_suffix("")
    base.parent.mkdir(parents=True, exist_ok=True)
    written = []
    for fmt in formats:
        f = str(fmt).lower().lstrip(".")
        if f in ("tif", "tiff"):
            out = base.with_suffix(".tif")
            fig.savefig(out, format="tiff", dpi=dpi, bbox_inches=bbox_inches, pad_inches=pad_inches,
                        transparent=transparent, pil_kwargs={"compression": "tiff_lzw"})
        elif f == "jpg" or f == "jpeg":
            out = base.with_suffix(".jpg")
            fig.savefig(out, format="jpeg", dpi=dpi, bbox_inches=bbox_inches, pad_inches=pad_inches,
                        transparent=transparent)
        else:
            out = base.with_suffix("." + f)
            fig.savefig(out, format=f, dpi=dpi, bbox_inches=bbox_inches, pad_inches=pad_inches,
                        transparent=transparent)
        written.append(str(out))
    return written


# ---------------------------------------------------------------------------
# Read-only table input: CSV / TSV / TXT / XLSX (stdlib only)
# ---------------------------------------------------------------------------
def _to_float(cell):
    s = "" if cell is None else str(cell).strip()
    if s == "" or s.lower() in ("na", "nan", "null", "--", "-"):
        return float("nan")
    s = s.replace("−", "-").replace(",", "")
    try:
        return float(s)
    except ValueError:
        return float("nan")


def _is_number_row(row):
    nums = 0
    total = 0
    for c in row:
        total += 1
        if not (isinstance(c, float) and np.isnan(c)):
            nums += 1
    return total > 0 and nums == total


def _read_xlsx(path):
    """Minimal first-sheet reader for .xlsx using zipfile + ElementTree (no openpyxl)."""
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        shared = []
        if "xl/sharedStrings.xml" in names:
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall("{*}si"):
                shared.append("".join(t.text or "" for t in si.iter() if t.tag.endswith("}t")))
        sheet_path = None
        if "xl/workbook.xml" in names and "xl/_rels/workbook.xml.rels" in names:
            wb = ET.fromstring(z.read("xl/workbook.xml"))
            rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
            rid = None
            for sh in wb.iter():
                if sh.tag.endswith("}sheet"):
                    rid = sh.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id") or sh.attrib.get("r:id")
                    break
            if rid:
                for rel in rels.iter():
                    if rel.tag.endswith("}Relationship") and rel.attrib.get("Id") == rid:
                        t = rel.attrib.get("Target", "").lstrip("/")
                        sheet_path = t if t.startswith("xl/") else ("xl/" + t)
                        break
        if not sheet_path or sheet_path not in names:
            cands = sorted(n for n in names if n.startswith("xl/worksheets/sheet") and n.endswith(".xml"))
            sheet_path = cands[0] if cands else None
        if not sheet_path:
            raise ValueError("no worksheet found in %s" % path)
        ws = ET.fromstring(z.read(sheet_path))
        rows = []
        for r in ws.iter():
            if not r.tag.endswith("}row"):
                continue
            cells = []
            for c in r:
                if not c.tag.endswith("}c"):
                    continue
                ref = c.attrib.get("r", "")
                m = re.match(r"([A-Z]+)", ref)
                col = 0
                if m:
                    for ch in m.group(1):
                        col = col * 26 + (ord(ch) - 64)
                    col -= 1
                while len(cells) < col:
                    cells.append("")
                t = c.attrib.get("t", "")
                v = None
                if t == "inlineStr":
                    v = "".join(x.text or "" for x in c.iter() if x.tag.endswith("}t"))
                else:
                    for ch in c:
                        if ch.tag.endswith("}v"):
                            v = ch.text
                            break
                    if t == "s" and v is not None:
                        try:
                            v = shared[int(v)]
                        except Exception:
                            pass
                cells.append("" if v is None else v)
            rows.append(cells)
    width = max((len(r) for r in rows), default=0)
    rows = [r + [""] * (width - len(r)) for r in rows]
    return rows


def read_table(path, delimiter=None, has_header=None, comments="#"):
    """Read a table into (headers: list[str], data: np.ndarray[float] with NaN for gaps).

    Supported: .csv .tsv .txt (delimiter auto/`,`/`tab`/`;`/`|`) and .xlsx first sheet.
    Strings in otherwise numeric columns become NaN; do not silently invent values.
    """
    p = Path(path)
    ext = p.suffix.lower()
    if ext in (".xlsx", ".xlsm"):
        raw = _read_xlsx(p)
        if not raw:
            return [], np.empty((0, 0))
        first = [_to_float(x) for x in raw[0]]
        if has_header is None:
            has_header = not _is_number_row(first)
        if has_header:
            headers = [str(x).strip() or ("col%d" % i) for i, x in enumerate(raw[0])]
            body = raw[1:]
        else:
            headers = ["col%d" % i for i in range(len(raw[0]))]
            body = raw
        data = np.array([[_to_float(x) for x in r] for r in body], dtype=float)
        if data.size == 0:
            data = np.empty((0, len(headers)))
        return headers, data

    lines = [ln for ln in p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
             if ln.strip() and not (comments and ln.lstrip().startswith(comments))]
    if not lines:
        return [], np.empty((0, 0))
    if delimiter is None:
        try:
            delimiter = csv.Sniffer().sniff("\n".join(lines[:20]), delimiters=",\t;|").delimiter
        except Exception:
            delimiter = "\t" if ("\t" in lines[0] and "," not in lines[0]) else ","
    rows = list(csv.reader(lines, delimiter=delimiter))
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    first = [_to_float(x) for x in rows[0]]
    if has_header is None:
        has_header = not _is_number_row(first)
    if has_header:
        headers = [str(x).strip() or ("col%d" % i) for i, x in enumerate(rows[0])]
        body = rows[1:]
    else:
        headers = ["col%d" % i for i in range(width)]
        body = rows
    data = np.array([[_to_float(x) for x in r] for r in body], dtype=float)
    if data.size == 0:
        data = np.empty((0, len(headers)))
    return headers, data