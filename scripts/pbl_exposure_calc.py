#!/usr/bin/env python3
"""
pbl_exposure_calc.py — Physically Based Lighting (PBL) & EV100 Exposure Calculator
Companion CLI tool for agents/lookdev-lighting-director.md.

Computes EV100 from physical camera parameters (Aperture, Shutter, ISO),
converts Lux to EV100, validates sun-to-shadow contrast ratios (EV stops),
and provides ready-to-use physical scene calibration presets.
"""

import argparse
import json
import math
import sys

PRESETS = {
    "noon": {
        "name": "Clear Noon Sun",
        "directional_lux": 110000,
        "sky_luminance_nits": 4500,
        "kelvin": 5800,
        "recommended_ev100": 14.5,
        "sun_shadow_contrast_stops": 4.0,
        "local_exposure_shadow_contrast": 0.7,
        "note": "Sunny-16 rule (f/16, 1/100s, ISO 100 ~= EV100 14.3). Calibrate with Exposure Compensation = 0.",
    },
    "overcast": {
        "name": "Overcast / Cloudy",
        "directional_lux": 12000,
        "sky_luminance_nits": 1500,
        "kelvin": 7500,
        "recommended_ev100": 10.5,
        "sun_shadow_contrast_stops": 1.5,
        "local_exposure_shadow_contrast": 0.75,
        "note": "Soft shadows, cool indirect sky fill; high Sky Light contribution.",
    },
    "golden_hour": {
        "name": "Golden Hour",
        "directional_lux": 5000,
        "sky_luminance_nits": 400,
        "kelvin": 3100,
        "recommended_ev100": 8.0,
        "sun_shadow_contrast_stops": 2.5,
        "local_exposure_shadow_contrast": 0.65,
        "note": "Warm key sun (3000K) paired with cool blue sky shadows for high color contrast.",
    },
    "interior": {
        "name": "Interior (Home / Office)",
        "directional_lux": 0,
        "ambient_lux": 300,
        "bulb_lumens": 1500,
        "kelvin": 3200,
        "recommended_ev100": 6.0,
        "sun_shadow_contrast_stops": 2.5,
        "local_exposure_shadow_contrast": 0.65,
        "note": "Use Local Exposure (Shadow Contrast >= 0.6) instead of fake fill light spam to protect exterior windows.",
    },
    "night": {
        "name": "Moonlit Night",
        "directional_lux": 0.25,
        "street_lamp_lumens": 8000,
        "kelvin": 8000,
        "recommended_ev100": -1.0,
        "sun_shadow_contrast_stops": 2.0,
        "local_exposure_shadow_contrast": 0.6,
        "note": "Low Lux (0.1-0.5) for moonlight; pair warm streetlamps (2200-3000K) against cool moon shadows.",
    },
}


def ev100_from_camera(aperture: float, shutter_sec: float, iso: float) -> float:
    """EV100 = log2((N^2 / t) * (100 / ISO))"""
    return math.log2((aperture ** 2 / shutter_sec) * (100.0 / iso))


def ev100_from_lux(lux: float, calibration_c: float = 250.0) -> float:
    """Approximate EV100 from incident illuminance in Lux (incident meter C=250)."""
    if lux <= 0:
        return -5.0
    return math.log2((lux * 100.0) / calibration_c)


def contrast_stops(bright_lux: float, shadow_lux: float) -> float:
    if bright_lux <= 0 or shadow_lux <= 0:
        return 0.0
    return math.log2(bright_lux / shadow_lux)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Physically Based Lighting (PBL) & EV100 Exposure Calculator"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_preset = sub.add_parser("preset", help="Show a ready-made physical scene calibration preset")
    p_preset.add_argument("scene", choices=list(PRESETS.keys()), help="Scene preset")
    p_preset.add_argument("--json", action="store_true")

    p_cam = sub.add_parser("camera", help="Compute EV100 from Aperture, Shutter Speed, and ISO")
    p_cam.add_argument("--aperture", type=float, required=True, help="f-stop (e.g., 16 or 2.8)")
    p_cam.add_argument("--shutter", type=float, required=True, help="Shutter time in seconds (e.g., 0.01 = 1/100s)")
    p_cam.add_argument("--iso", type=float, default=100.0, help="ISO sensitivity (default: 100)")

    p_lux = sub.add_parser("lux", help="Compute target EV100 and optional sun-shadow contrast from Lux")
    p_lux.add_argument("--sun-lux", type=float, required=True, help="Lit area illuminance in Lux")
    p_lux.add_argument("--shadow-lux", type=float, default=None, help="Shadowed area illuminance in Lux")

    args = parser.parse_args()

    if args.cmd == "preset":
        data = PRESETS[args.scene]
        if args.json:
            print(json.dumps(data, indent=2))
        else:
            print(f"=== PBL PRESET: {data['name']} ===")
            for k, v in data.items():
                if k != "name":
                    print(f"  {k:<32}: {v}")
        return 0

    if args.cmd == "camera":
        ev = ev100_from_camera(args.aperture, args.shutter, args.iso)
        print(f"Camera: f/{args.aperture} | {args.shutter}s | ISO {args.iso:.0f}  -->  EV100 = {ev:.2f}")
        return 0

    if args.cmd == "lux":
        ev = ev100_from_lux(args.sun_lux)
        print(f"Lit Area: {args.sun_lux:,.2f} lux  -->  Recommended EV100 ~= {ev:.2f}")
        if args.shadow_lux is not None:
            stops = contrast_stops(args.sun_lux, args.shadow_lux)
            status = "Natural range (~2-4 stops)" if 1.5 <= stops <= 4.5 else "Warning: contrast too flat or overly harsh!"
            print(f"Shadow  : {args.shadow_lux:,.2f} lux  -->  Contrast Ratio = {stops:.2f} EV stops ({status})")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
