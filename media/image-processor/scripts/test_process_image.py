#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""process-image.py 离线回归：--convert 必须决定默认后缀与实际编码格式。"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

SCRIPT = Path(__file__).with_name("process-image.py")


def run_cli(inp, *args):
    return subprocess.run([sys.executable, str(SCRIPT), str(inp), *args],
                          capture_output=True, text=True)


def out_path(proc):
    line = [ln for ln in proc.stdout.splitlines() if "处理完成:" in ln][-1]
    return Path(line.split("处理完成:", 1)[1].strip())


class ConvertBehaviorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.src = self.dir / "a.png"
        Image.new("RGB", (40, 30), (200, 20, 20)).save(self.src)

    def test_default_without_convert_stays_png(self):
        r = run_cli(self.src)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        p = out_path(r)
        self.assertEqual(p.name, "a_processed.png")
        with Image.open(p) as im:
            self.assertEqual(im.format, "PNG")

    def test_convert_webp_changes_default_suffix_and_bytes(self):
        r = run_cli(self.src, "--convert", "webp")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        p = out_path(r)
        self.assertEqual(p.name, "a_processed.webp")
        with Image.open(p) as im:
            self.assertEqual(im.format, "WEBP")
            self.assertEqual(im.size, (40, 30))

    def test_convert_jpg_with_compress(self):
        r = run_cli(self.src, "--convert", "jpg", "--compress", "80")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        p = out_path(r)
        self.assertEqual(p.name, "a_processed.jpg")
        with Image.open(p) as im:
            self.assertEqual(im.format, "JPEG")
            self.assertEqual(im.size, (40, 30))

    def test_explicit_output_path_still_wins(self):
        dst = self.dir / "custom.webp"
        r = run_cli(self.src, "--convert", "webp", "--output", str(dst))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(out_path(r), dst)
        with Image.open(dst) as im:
            self.assertEqual(im.format, "WEBP")

    def test_round_with_convert_webp_keeps_alpha_and_extension(self):
        r = run_cli(self.src, "--round", "8", "--convert", "webp")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        p = out_path(r)
        self.assertEqual(p.suffix, ".webp")
        with Image.open(p) as im:
            self.assertEqual(im.format, "WEBP")
            self.assertEqual(im.mode, "RGBA")
            self.assertEqual(im.getpixel((0, 0))[3], 0)

    def test_invalid_convert_rejected_without_output(self):
        r = run_cli(self.src, "--convert", "xyz")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--convert", r.stdout + r.stderr)
        self.assertEqual(list(self.dir.glob("a_processed.*")), [])


if __name__ == "__main__":
    unittest.main()
