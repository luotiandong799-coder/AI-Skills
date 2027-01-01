#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Regression tests for lon/lat bbox detection in choropleth_map.render_thematic_map."""
from __future__ import annotations

import math
import os
import sys
import unittest

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import matplotlib.pyplot as plt  # noqa: E402  (choropleth_map sets Agg before this)
import choropleth_map as cm  # noqa: E402


def _strip_features(xmin, xmax, ymin, ymax, n=3):
    """Build n vertical polygon strips covering the exact bbox xmin..xmax / ymin..ymax."""
    step = (xmax - xmin) / n
    feats = []
    for i in range(n):
        x0 = xmin + i * step
        x1 = xmin + (i + 1) * step
        ring = [[x0, ymin], [x1, ymin], [x1, ymax], [x0, ymax], [x0, ymin]]
        feats.append({
            "type": "Feature",
            "properties": {"key": f"R{i}", "name": f"区{i}"},
            "geometry": {"type": "Polygon", "coordinates": [ring]},
        })
    return {"type": "FeatureCollection", "features": feats}


def _render_bbox(xmin, xmax, ymin, ymax):
    geo = _strip_features(xmin, xmax, ymin, ymax)
    feats, _ = cm.read_geojson(geo)
    values = {f["props"]["key"]: i + 1 for i, f in enumerate(feats)}
    fig, audit, _ = cm.render_thematic_map(
        feats, values, key_field="key", label_field="name", title="bbox test",
        method="NaturalBreaks", k=2, bar_topn=0, outbase=None, formats=("png",),
    )
    plt.close(fig)
    return audit


class ChoroplethLonLatTest(unittest.TestCase):
    def test_china_extent_span_over_60_is_lonlat(self):
        # China mainland extent: 73..135E (span 62 deg), 18..53N.
        audit = _render_bbox(73.0, 135.0, 18.0, 53.0)
        expected_aspect = 1.0 / max(math.cos(math.radians(0.5 * (18.0 + 53.0))), 0.2)
        self.assertTrue(audit["is_lonlat"], audit)
        self.assertAlmostEqual(audit["aspect_used"], round(expected_aspect, 4), places=4)
        self.assertIn("未投影经纬度", audit["note"])

    def test_world_extent_is_lonlat(self):
        audit = _render_bbox(-180.0, 180.0, -60.0, 70.0)
        self.assertTrue(audit["is_lonlat"], audit)
        self.assertIn("未投影经纬度", audit["note"])

    def test_small_regional_lonlat_still_detected(self):
        audit = _render_bbox(112.0, 114.0, 22.0, 24.0)
        self.assertTrue(audit["is_lonlat"], audit)

    def test_projected_metre_bbox_is_not_lonlat(self):
        # UTM-like projected metres far outside the lon/lat domain.
        audit = _render_bbox(500000.0, 600000.0, 3000000.0, 3100000.0)
        self.assertFalse(audit["is_lonlat"], audit)
        self.assertEqual(audit["aspect_used"], 1.0)
        self.assertIn("平面投影坐标", audit["note"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
