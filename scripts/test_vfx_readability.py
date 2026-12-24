#!/usr/bin/env python3
"""Tests for vfx_readability_audit.py. Run: python scripts/test_vfx_readability.py"""

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vfx_readability_audit as audit

KIT = json.loads((audit.PALETTES.parent / "vfx-readability-example_kit.json").read_text(encoding="utf-8"))


class KitTests(unittest.TestCase):
    def rules(self, index, level="fail", **change):
        kit = copy.deepcopy(KIT)
        kit["effects"][index].update(change)
        return {f["rule"] for f in audit.audit_kit(kit) if f["level"] == level}

    def test_example_is_clean(self):
        self.assertEqual(audit.audit_kit(KIT), [])

    def test_each_rule_fires(self):
        cases = [
            (0, {"size": 900}, "hierarchy"),
            (1, {"primary_opacity": 0.95}, "hierarchy"),
            (0, {"motion_blur": False}, "motion"),
            (2, {"visual_extent": [75, 75]}, "hit_area"),
            (2, {"visual_extent": [200, 150]}, "hit_area"),
            (2, {"indicator": "#28c0fc"}, "indicator"),
            (2, {"secondary": ["#1030f0"], "secondary_opacity": 0.8}, "complement"),
            (2, {"secondary_opacity": 0.9}, "focus"),
            (0, {"primary": "#ffffff"}, "extremes"),
            (2, {"timing_ms": {"main": 200, "dissipation": 100}}, "timing"),
        ]
        for index, change, rule in cases:
            with self.subTest(rule=rule, change=change):
                self.assertIn(rule, self.rules(index, **change))

    def test_quiet_complement_is_allowed(self):
        self.assertNotIn("complement", self.rules(2, secondary=["#1030f0"], secondary_opacity=0.3))

    def test_warnings(self):
        self.assertIn("easing", self.rules(3, "warn", easing="linear"))
        self.assertIn("linger", self.rules(
            2, "warn", timing_ms={"anticipation": 100, "main": 100, "dissipation": 900}))

    def test_bad_input(self):
        for bad in ({}, {"effects": []}, {"effects": [{"name": "x", "tier": "huge", "primary": "#ffffff"}]},
                    {"effects": [{"name": "x", "tier": "basic", "primary": "red"}]}):
            with self.assertRaises(audit.InputError):
                audit.audit_kit(bad)


class FrameTests(unittest.TestCase):
    def run_frame(self, draw, hit="ellipse:100,100,60,60"):
        try:
            from PIL import Image, ImageDraw
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("numpy and Pillow not installed")
        with tempfile.TemporaryDirectory() as tmp:
            clean, fx = Path(tmp, "clean.png"), Path(tmp, "fx.png")
            image = Image.new("RGB", (200, 200), (70, 75, 60))
            image.save(clean)
            draw(ImageDraw.Draw(image))
            image.save(fx)
            metrics, findings = audit.audit_frame(fx, clean, hit)
            return metrics, {f["rule"] for f in findings}

    def test_ring_on_boundary_passes(self):
        metrics, rules = self.run_frame(lambda d: d.ellipse((40, 40, 160, 160), outline=(240, 200, 60), width=4))
        self.assertEqual(rules, set())
        self.assertEqual(metrics["edge_coverage"], 1.0)

    def test_half_size_blast_fails(self):
        self.assertIn("hit_area", self.run_frame(lambda d: d.ellipse((70, 70, 130, 130), fill=(240, 200, 60)))[1])

    def test_oversized_blast_fails(self):
        metrics, rules = self.run_frame(lambda d: d.ellipse((10, 10, 190, 190), fill=(240, 200, 60)))
        self.assertIn("hit_area", rules)
        self.assertGreater(metrics["spill"], 0.3)

    def test_rect_area(self):
        self.assertEqual(self.run_frame(
            lambda d: d.rectangle((20, 70, 180, 130), outline=(240, 200, 60), width=4),
            "rect:100,100,80,30")[1], set())

    def test_clipping_and_low_contrast(self):
        self.assertIn("extremes", self.run_frame(lambda d: d.ellipse((40, 40, 160, 160), fill=(255, 255, 255)))[1])
        self.assertIn("contrast", self.run_frame(lambda d: d.ellipse((40, 40, 160, 160), fill=(95, 100, 85)))[1])


if __name__ == "__main__":
    unittest.main()
