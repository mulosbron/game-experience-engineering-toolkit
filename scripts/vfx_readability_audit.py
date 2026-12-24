#!/usr/bin/env python3
"""Check game VFX for readability: hierarchy, color, hit area and timing.

  kit      audit a JSON list of effects (standard library only)
  frame    measure a rendered effect against the same frame without it
           (needs numpy and Pillow)
  palette  print the starting palettes

The rules come from references/vfx-readability.md. Numeric limits are toolkit
defaults, not published figures, and can be changed in LIMITS.
Exit code: 0 no failures, 1 at least one failure, 2 bad input.
"""

import argparse
import colorsys
import json
import math
import sys
from pathlib import Path

TIERS = ["idle", "basic", "defensive", "damage", "game_changer", "ultimate"]
QUIET = ("idle", "defensive")
LOUD = ("damage", "game_changer", "ultimate")
LIMITS = {
    "extent_tolerance": 0.10,   # visual edge may differ from the hit area by 10%
    "loud_sat": 0.60,           # both colors above this can compete
    "loud_opacity": 0.60,
    "complement_deg": 30.0,     # distance from an exact 180 degree opposite
    "extreme_low": 0.02,        # value or saturation treated as 0%
    "extreme_high": 0.98,       # value treated as 100%
    "min_contrast": 0.25,       # effect highlight against nearby background
    "max_clipped": 0.10,        # share of effect pixels at pure white or black
    "max_spill": 0.15,          # share of effect energy outside the hit area
    "min_edge": 0.60,           # share of the hit boundary that is drawn
}
PALETTES = Path(__file__).resolve().parent.parent / "tools" / "vfx-readability-palettes.json"


class InputError(Exception):
    pass


def hsv(code):
    text = str(code).lstrip("#")
    try:
        if len(text) != 6:
            raise ValueError
        rgb = [int(text[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    except ValueError:
        raise InputError(f"bad color {code!r}, expected #rrggbb") from None
    h, s, v = colorsys.rgb_to_hsv(*rgb)
    return h * 360, s, v


def hue_gap(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def number(effect, key, low=0.0, high=math.inf):
    value = effect.get(key)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise InputError(f"{effect.get('name')}: {key} must be a number in [{low}, {high}]")
    return float(value)


def measure(effect):
    primary = hsv(effect["primary"])
    secondary = [hsv(c) for c in effect.get("secondary", [])]
    values = [c[2] for c in [primary, *secondary]]
    return {
        "opacity": number(effect, "primary_opacity", 0, 1),
        "saturation": primary[1],
        "value range": max(values) - min(values) if secondary else None,
        "size": number(effect, "size"),
    }


def audit_kit(kit):
    effects = kit.get("effects") if isinstance(kit, dict) else None
    if not isinstance(effects, list) or not effects:
        raise InputError("expected an object with a non-empty 'effects' list")
    out = []

    def add(level, name, rule, message):
        out.append({"level": level, "effect": name, "rule": rule, "message": message})

    measured = []
    for e in effects:
        if not isinstance(e, dict) or not all(k in e for k in ("name", "tier", "primary")):
            raise InputError("every effect needs name, tier and primary")
        name = e["name"]
        if e["tier"] not in TIERS:
            raise InputError(f"{name}: tier must be one of {', '.join(TIERS)}")
        m = measure(e)
        measured.append((name, e["tier"], m))
        h, s, v = hsv(e["primary"])
        p_op = m["opacity"]
        s_op = number(e, "secondary_opacity", 0, 1)

        if v >= LIMITS["extreme_high"] and s <= LIMITS["extreme_low"]:
            add("fail", name, "extremes", "primary is pure white and will read as UI")
        elif v <= LIMITS["extreme_low"]:
            add("fail", name, "extremes", "primary is pure black and will read as environment")
        elif s >= LIMITS["extreme_high"]:
            add("warn", name, "extremes", "primary is fully saturated, the band used by UI")

        if p_op is not None and s_op is not None and e.get("secondary") and s_op >= p_op:
            add("fail", name, "focus", "secondary is as opaque as the primary")
        for code in e.get("secondary", []):
            h2, s2, _ = hsv(code)
            if s > 0.1 and s2 > 0.1 and hue_gap(h, h2) >= 180 - LIMITS["complement_deg"]:
                loud = s2 >= LIMITS["loud_sat"] and (s_op is None or s_op >= LIMITS["loud_opacity"])
                if loud:
                    add("fail", name, "complement",
                        f"{code} opposes the primary and is as loud; lower its saturation or opacity")

        vis, hit = e.get("visual_extent"), e.get("hit_extent")
        if hit is not None:
            if vis is None:
                add("warn", name, "hit_area", "hit_extent is set but visual_extent is not")
            else:
                try:
                    pairs = [(float(a), float(b)) for a, b in zip(vis, hit)]
                except (TypeError, ValueError):
                    raise InputError(f"{name}: extents must be lists of numbers") from None
                if len(vis) != len(hit) or not pairs or any(b <= 0 for _, b in pairs):
                    raise InputError(f"{name}: extents need equal length and positive hit sizes")
                for a, b in pairs:
                    off = a / b - 1
                    if abs(off) > LIMITS["extent_tolerance"]:
                        side = "larger" if off > 0 else "smaller"
                        add("fail", name, "hit_area", f"visual edge is {abs(off):.0%} {side} than the hit area")
                        break
        elif e["tier"] in LOUD:
            add("warn", name, "hit_area", "no hit_extent, area accuracy was not checked")

        if e.get("team") in ("ally", "enemy") and e.get("indicator"):
            ih = hsv(e["indicator"])[0]
            ok = 180 <= ih <= 270 if e["team"] == "ally" else ih >= 330 or ih <= 25
            if not ok:
                add("fail", name, "indicator", f"{e['team']} indicator hue {ih:.0f} is outside its band")

        if e.get("fast") and not e.get("motion_blur"):
            add("fail", name, "motion", "fast effect has no directional blur or stretch")
        if e.get("easing") == "linear" and e["tier"] in LOUD:
            add("warn", name, "easing", "linear timing on a high-impact effect")

        t = e.get("timing_ms")
        if t is None:
            add("warn", name, "timing", "no timing_ms, phases were not checked")
        else:
            phases = {k: number({**t, "name": name}, k) or 0.0
                      for k in ("anticipation", "main", "dissipation")}
            for k in ("anticipation", "dissipation"):
                if phases[k] == 0:
                    add("fail", name, "timing", f"no {k} phase")
            if phases["dissipation"] > phases["anticipation"] + phases["main"]:
                add("warn", name, "linger", "dissipation outlasts the rest of the effect")

    def compare(high, low, key, strict):
        (hn, _, hm), (ln, lt, lm) = high, low
        a, b = hm[key], lm[key]
        if a is not None and b is not None and (a < b - 1e-6 or (strict and a <= b)):
            add("fail", hn, "hierarchy", f"{key} {a:.2f} does not beat {lt} effect {ln} ({b:.2f})")

    for high in measured:
        for low in measured:
            if high[1] == "ultimate" and low[1] != "ultimate":
                for key in ("opacity", "saturation", "value range", "size"):
                    compare(high, low, key, key == "size")
            elif high[1] in ("damage", "game_changer") and low[1] in QUIET:
                for key in ("opacity", "saturation"):
                    compare(high, low, key, True)
    return out


def parse_area(text):
    kind, _, rest = text.partition(":")
    try:
        n = [float(x) for x in rest.split(",")]
    except ValueError:
        n = []
    if kind not in ("ellipse", "rect") or len(n) != 4 or n[2] <= 0 or n[3] <= 0:
        raise InputError("--hit must be ellipse:cx,cy,rx,ry or rect:cx,cy,half_w,half_h (pixels)")
    return kind, n


def audit_frame(effect_path, clean_path, hit=None, threshold=0.06):
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        raise InputError("frame needs numpy and Pillow") from None
    try:
        with Image.open(effect_path) as a, Image.open(clean_path) as b:
            fx = np.asarray(a.convert("RGB"), dtype=np.float32) / 255
            bg = np.asarray(b.convert("RGB"), dtype=np.float32) / 255
    except OSError as err:
        raise InputError(str(err)) from None
    if fx.shape != bg.shape:
        raise InputError("frames differ in size")
    diff = np.abs(fx - bg).max(axis=2)
    mask = diff > threshold
    if not mask.any():
        raise InputError("frames are identical, no effect found")
    weights = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    luma, under = fx @ weights, bg @ weights
    px = fx[mask]
    ys, xs = np.nonzero(mask)
    pad = 24
    box = (slice(max(ys.min() - pad, 0), ys.max() + pad + 1),
           slice(max(xs.min() - pad, 0), xs.max() + pad + 1))
    around = float(np.median(under[box]))
    low, high = (float(x) for x in np.percentile(luma[mask], [5, 95]))
    clipped = float(((px.min(axis=1) >= 0.98) | (px.max(axis=1) <= 0.02)).mean())
    contrast = max(abs(high - around), abs(low - around))
    m = {"effect_pixels": int(mask.sum()), "screen_share": float(mask.mean()),
         "luma_low": low, "luma_high": high, "background_luma": around,
         "contrast": contrast, "clipped_share": clipped}
    out = []

    def add(level, rule, message):
        out.append({"level": level, "effect": Path(effect_path).name, "rule": rule, "message": message})

    if contrast < LIMITS["min_contrast"]:
        add("fail", "contrast", f"contrast {contrast:.2f} is below {LIMITS['min_contrast']}")
    if clipped > LIMITS["max_clipped"]:
        add("fail", "extremes", f"{clipped:.0%} of effect pixels are pure white or black")
    if hit:
        kind, (cx, cy, rx, ry) = parse_area(hit)
        gy, gx = np.mgrid[0:fx.shape[0], 0:fx.shape[1]]
        nx, ny = (gx - cx) / rx, (gy - cy) / ry
        dist = np.hypot(nx, ny) if kind == "ellipse" else np.maximum(abs(nx), abs(ny))
        energy = np.where(mask, diff, 0)
        spill = float(energy[dist > 1 + LIMITS["extent_tolerance"]].sum() / energy.sum())
        band = mask & (abs(dist - 1) <= LIMITS["extent_tolerance"])
        sectors = ((np.arctan2(ny[band], nx[band]) + math.pi) / (2 * math.pi) * 36).astype(int) % 36
        edge = len(np.unique(sectors)) / 36
        m.update(spill=spill, edge_coverage=edge)
        if spill > LIMITS["max_spill"]:
            add("fail", "hit_area", f"{spill:.0%} of the effect lies outside the hit area")
        if edge < LIMITS["min_edge"]:
            add("fail", "hit_area", f"only {edge:.0%} of the hit boundary is drawn")
    return m, out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("kit", help="audit a JSON effect kit")
    p.add_argument("path")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("frame", help="measure a rendered frame")
    p.add_argument("--effect", required=True, help="frame with the effect")
    p.add_argument("--clean", required=True, help="same frame without the effect")
    p.add_argument("--hit", help="ellipse:cx,cy,rx,ry or rect:cx,cy,half_w,half_h in pixels")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("palette", help="print starting palettes")
    p.add_argument("name", nargs="?")
    args = ap.parse_args(argv)
    metrics = None
    try:
        if args.cmd == "palette":
            data = json.loads(PALETTES.read_text(encoding="utf-8"))["palettes"]
            if args.name and args.name not in data:
                raise InputError(f"unknown palette, choose from {', '.join(data)}")
            print(json.dumps({args.name: data[args.name]} if args.name else data))
            return 0
        if args.cmd == "kit":
            try:
                kit = json.loads(Path(args.path).read_text(encoding="utf-8"))
            except (OSError, ValueError) as err:
                raise InputError(str(err)) from None
            findings = audit_kit(kit)
        else:
            metrics, findings = audit_frame(args.effect, args.clean, args.hit)
    except InputError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    failed = any(f["level"] == "fail" for f in findings)
    if args.json:
        print(json.dumps({"ok": not failed, "metrics": metrics, "findings": findings}, indent=2))
    else:
        for k, v in (metrics or {}).items():
            print(f"{k}: {v:.3f}" if isinstance(v, float) else f"{k}: {v}")
        for f in findings:
            print(f"{f['level'].upper()} {f['effect']} [{f['rule']}] {f['message']}")
        print("FAILED" if failed else "PASSED")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
