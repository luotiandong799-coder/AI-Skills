#!/usr/bin/env python3
"""Offline regression tests for render_visio.py spec validation (no Visio needed)."""
import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "render_visio.py"
_spec = importlib.util.spec_from_file_location("render_visio_under_test", SCRIPT)
rv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rv)


def valid_spec():
    return {
        "page": {"width_mm": 180, "height_mm": 90, "unit": "mm", "title": "flow"},
        "style": {
            "font": "Arial",
            "font_size_pt": 9,
            "fill": "#FFFFFF",
            "line": "#2F3437",
            "line_width_pt": 1,
            "text_color": "#1F2937",
            "corner_radius_mm": 0,
        },
        "nodes": [
            {
                "id": "input",
                "label": "Input",
                "shape": "parallelogram",
                "x_mm": 10,
                "y_mm": 32,
                "width_mm": 34,
                "height_mm": 18,
                "fill": "#EAF2FF",
                "line": "#245CA8",
                "text_color": "#111111",
                "line_width_pt": 0.5,
                "font_size_pt": 10,
                "font": "Times New Roman",
                "corner_radius_mm": 1.5,
            },
            {
                "id": "head",
                "label": "Head",
                "shape": "rounded_rectangle",
                "x_mm": 100,
                "y_mm": 28,
                "width_mm": 46,
                "height_mm": 26,
            },
        ],
        "edges": [
            {"id": "e1", "from": "input", "to": "head", "arrow": "end", "line": "#245CA8", "line_width_pt": 1}
        ],
        "lines": [
            {"id": "l1", "points_mm": [{"x": 0, "y": 0}, {"x": 10, "y": 10}], "arrow": "both", "line": "#2F3437"}
        ],
        "annotations": [
            {
                "id": "note",
                "text": "legend",
                "x_mm": 150,
                "y_mm": 70,
                "width_mm": 20,
                "height_mm": 8,
                "text_color": "#333333",
                "font_size_pt": 8,
            }
        ],
    }


class RenderVisioValidationTests(unittest.TestCase):
    def test_valid_spec_passes_python_and_cli_dry_run(self):
        spec = valid_spec()
        rv.validate_spec(spec)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "spec.json"
            p.write_text(json.dumps(spec), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), str(p), "--dry-run"],
                capture_output=True,
                text=True,
            )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Spec valid", proc.stdout)

    def test_malformed_hex_colors_rejected(self):
        cases = [
            ("node fill name", lambda s: s["nodes"][0].__setitem__("fill", "red")),
            ("node fill 3-digit", lambda s: s["nodes"][0].__setitem__("fill", "#FFF")),
            ("node line bad digit", lambda s: s["nodes"][0].__setitem__("line", "#12345G")),
            ("node text_color null", lambda s: s["nodes"][0].__setitem__("text_color", None)),
            ("style fill null", lambda s: s["style"].__setitem__("fill", None)),
            ("style line 8-digit", lambda s: s["style"].__setitem__("line", "#11223344")),
            ("edge line function", lambda s: s["edges"][0].__setitem__("line", "rgb(0,0,0)")),
            ("line line short", lambda s: s["lines"][0].__setitem__("line", "#12")),
            ("annotation text_color name", lambda s: s["annotations"][0].__setitem__("text_color", "blue")),
        ]
        for label, mutate in cases:
            with self.subTest(label):
                spec = copy.deepcopy(valid_spec())
                mutate(spec)
                with self.assertRaises(rv.SpecError):
                    rv.validate_spec(spec)

    def test_non_positive_dimensions_rejected(self):
        cases = [
            ("page width zero", lambda s: s["page"].__setitem__("width_mm", 0)),
            ("page height negative", lambda s: s["page"].__setitem__("height_mm", -1)),
            ("node width zero", lambda s: s["nodes"][0].__setitem__("width_mm", 0)),
            ("node height negative", lambda s: s["nodes"][1].__setitem__("height_mm", -2)),
            ("annotation width zero", lambda s: s["annotations"][0].__setitem__("width_mm", 0)),
            ("annotation height negative", lambda s: s["annotations"][0].__setitem__("height_mm", -0.5)),
        ]
        for label, mutate in cases:
            with self.subTest(label):
                spec = copy.deepcopy(valid_spec())
                mutate(spec)
                with self.assertRaises(rv.SpecError):
                    rv.validate_spec(spec)

    def test_boolean_and_non_finite_numbers_rejected(self):
        cases = [
            ("node x_mm bool", lambda s: s["nodes"][0].__setitem__("x_mm", True)),
            ("page width nan", lambda s: s["page"].__setitem__("width_mm", float("nan"))),
            ("node height inf", lambda s: s["nodes"][0].__setitem__("height_mm", float("inf"))),
            ("annotation y_mm bool", lambda s: s["annotations"][0].__setitem__("y_mm", False)),
            ("line point x nan", lambda s: s["lines"][0]["points_mm"][0].__setitem__("x", float("nan"))),
        ]
        for label, mutate in cases:
            with self.subTest(label):
                spec = copy.deepcopy(valid_spec())
                mutate(spec)
                with self.assertRaises(rv.SpecError):
                    rv.validate_spec(spec)

    def test_style_must_be_object(self):
        for bad in ([], None, "clean"):
            spec = valid_spec()
            spec["style"] = bad
            with self.assertRaises(rv.SpecError):
                rv.validate_spec(spec)

    def test_optional_style_types_and_ranges(self):
        ok = valid_spec()
        ok["nodes"][1]["corner_radius_mm"] = 0
        ok["edges"][0]["line_width_pt"] = 0.25
        rv.validate_spec(ok)

        bad_cases = [
            ("font non-string", lambda s: s["style"].__setitem__("font", 9)),
            ("font blank", lambda s: s["nodes"][0].__setitem__("font", "  ")),
            ("line_width zero", lambda s: s["nodes"][0].__setitem__("line_width_pt", 0)),
            ("font_size string", lambda s: s["nodes"][0].__setitem__("font_size_pt", "9")),
            ("corner radius negative", lambda s: s["style"].__setitem__("corner_radius_mm", -1)),
            ("annotation font_size zero", lambda s: s["annotations"][0].__setitem__("font_size_pt", 0)),
            ("edge line_width negative", lambda s: s["edges"][0].__setitem__("line_width_pt", -1)),
        ]
        for label, mutate in bad_cases:
            with self.subTest(label):
                spec = copy.deepcopy(valid_spec())
                mutate(spec)
                with self.assertRaises(rv.SpecError):
                    rv.validate_spec(spec)

    def test_arrow_values(self):
        for good in ("none", "end", "both"):
            spec = valid_spec()
            spec["edges"][0]["arrow"] = good
            spec["lines"][0]["arrow"] = good
            rv.validate_spec(spec)
        for bad in ("start", "strt", "", None):
            with self.subTest(bad):
                spec = valid_spec()
                spec["edges"][0]["arrow"] = bad
                with self.assertRaises(rv.SpecError):
                    rv.validate_spec(spec)
                spec = valid_spec()
                spec["lines"][0]["arrow"] = bad
                with self.assertRaises(rv.SpecError):
                    rv.validate_spec(spec)

    def test_cli_dry_run_rejects_bad_color_without_traceback(self):
        spec = valid_spec()
        spec["nodes"][0]["fill"] = "red"
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bad.json"
            p.write_text(json.dumps(spec), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), str(p), "--dry-run"],
                capture_output=True,
                text=True,
            )
        self.assertEqual(proc.returncode, 1)
        self.assertIn("ERROR:", proc.stderr)
        self.assertIn("#RRGGBB", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
