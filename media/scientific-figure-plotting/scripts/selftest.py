#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""selftest.py - end-to-end smoke test for the scientific-figure-plotting toolkit.

Builds a small 2-panel figure with synthetic data (numpy only), exports PDF/PNG/SVG
via figstyle.save_figure, then runs verify_figure.py on the output.

Usage:
    python selftest.py [--out DIR]      (default: a temp directory, cleaned up never)
Exit code 0 and final line "SELFTEST OK" = toolkit works on this Python.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import figstyle  # noqa: E402


def build(outdir: Path):
    outdir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(7)

    # 1) synthetic time series -> CSV -> read back with read_table (exercises CSV path)
    t = np.linspace(0, 10, 41)
    y1 = 2.5 * np.sin(t) + 0.3 * rng.standard_normal(t.size) + 5.0
    y2 = 2.0 * np.cos(0.8 * t) + 0.3 * rng.standard_normal(t.size) + 4.0
    csv_path = outdir / "demo_data.csv"
    with open(csv_path, "w", encoding="utf-8") as f:
        f.write("time_s,signal_a,signal_b\n")
        for a, b, c in zip(t, y1, y2):
            f.write("%.4f,%.4f,%.4f\n" % (a, b, c))
    headers, data = figstyle.read_table(csv_path)
    assert headers == ["time_s", "signal_a", "signal_b"], headers
    assert data.shape == (41, 3), data.shape

    # 2) figure
    font = figstyle.apply_style(base=9, zh=False)
    colors = figstyle.palette("okabe-ito")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figstyle.figure_size(183, 70),
                                   gridspec_kw={"wspace": 0.35})

    x, ya, yb = data[:, 0], data[:, 1], data[:, 2]
    ax1.plot(x, ya, color=colors[0], label="Sample A")
    ax1.fill_between(x, ya - 0.35, ya + 0.35, color=colors[0], alpha=0.18, linewidth=0)
    ax1.plot(x, yb, color=colors[4], label="Sample B", linestyle="--")
    ax1.set_xlabel("Time (s)")
    ax1.set_ylabel("Signal (a.u.)")
    ax1.legend(loc="upper right", ncol=2)
    ax1.set_title("Dynamic response")

    groups = ["Ctrl", "Low", "High"]
    means = np.array([1.0, 1.6, 2.3])
    errs = np.array([0.12, 0.18, 0.15])
    ax2.bar(groups, means, yerr=errs, capsize=3, color=colors[:3], width=0.62,
            edgecolor="#222222", linewidth=0.6)
    ax2.set_ylabel("Relative activity")
    ax2.set_title("Group comparison")
    figstyle.label_panels(fig, [ax1, ax2], fontsize=10)

    outbase = outdir / "demo_figure"
    written = figstyle.save_figure(fig, outbase, formats=("pdf", "png", "svg"), dpi=300)
    plt.close(fig)
    return font, written


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="output directory (default: temp dir)")
    args = ap.parse_args(argv)
    outdir = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="fig_selftest_"))

    import matplotlib as mpl
    print("python      :", sys.version.split()[0])
    print("matplotlib  :", mpl.__version__, "| numpy:", np.__version__)
    font, written = build(outdir)
    print("font chosen :", font)
    for w in written:
        p = Path(w)
        print("written     : %s (%.1f KB)" % (p, p.stat().st_size / 1024.0))

    cmd = [sys.executable, str(HERE / "verify_figure.py"), str(outdir / "demo_figure"), "--min-text", "6"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    print(proc.stdout.rstrip())
    if proc.stderr.strip():
        print(proc.stderr.rstrip())
    if proc.returncode != 0:
        print("SELFTEST FAIL")
        return 1
    print("output dir  :", outdir)
    print("SELFTEST OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())