#!/usr/bin/env python3
"""
lookdev_frame_budget_calc.py — LookDev & Lighting GPU Frame Budget Calculator
Companion CLI tool for agents/lookdev-lighting-director.md.

Calculates total frame budget (ms), LookDev allocated share, and estimated GPU cost
based on target FPS, game dimension (2D/2.5D/3D), platform, and selected LookDev
features; flags game-type mismatches and triggers Tier-Down warnings on overruns.
"""

import argparse
import json
import sys

# Platform GPU cost multipliers (1.0 = Current-Gen Console / PS5 1080p-1440p baseline)
PLATFORM_MULTIPLIERS = {
    "high_pc": 0.65,     # RTX 4070+ / RX 7800+
    "console": 1.00,     # PS5 / Xbox Series X
    "mid_pc": 1.25,      # RTX 3060 / RX 6600
    "handheld": 1.85,    # Steam Deck / ROG Ally
    "mobile": 2.60,      # Mid-to-high tier mobile GPU
    "vr": 1.55,          # Dual-eye stereo rendering overhead
}

# Recommended LookDev & Lighting share of total frame time by dimension
DIMENSION_LOOKDEV_SHARE = {
    "2d": 0.25,
    "2.5d": 0.35,
    "3d": 0.42,
}

# Baseline GPU feature costs (ms @ console 1080p-1440p)
FEATURE_COSTS_MS = {
    # GI
    "gi_none": 0.0,
    "gi_baked": 0.15,
    "gi_ssgi": 1.40,
    "gi_ddgi": 1.80,
    "gi_lumen_low": 2.10,    # ~1/8 ray/px
    "gi_lumen_std": 3.70,    # ~0.5 ray/px PS5 baseline
    "gi_lumen_hwrt": 5.20,
    "gi_pathtracing": 11.50,
    # Shadows
    "shadow_none": 0.0,
    "shadow_2d": 0.25,
    "shadow_csm_pcf": 1.20,
    "shadow_csm_pcss": 1.45,
    "shadow_vsm": 2.60,
    "shadow_rt": 3.20,
    # AO
    "ao_none": 0.0,
    "ao_baked": 0.0,
    "ao_gtao": 0.50,
    "ao_ssao": 0.60,
    "ao_hbao": 1.10,
    "ao_dfao": 0.95,
    "ao_rtao": 1.85,
    # Reflections
    "refl_none": 0.0,
    "refl_probes": 0.10,
    "refl_ssr": 1.60,
    "refl_planar": 2.40,
    "refl_rt": 2.80,
    # Post + AA
    "aa_none": 0.0,
    "aa_fxaa_smaa": 0.30,
    "aa_msaa4x": 0.90,
    "aa_taa": 0.65,
    "aa_tsr_dlss_fsr": 1.15,
    "post_basic": 0.45,      # Tonemap + Bloom + Color Grading
    "post_heavy": 1.40,      # + DoF + Convolution Bloom + Motion Blur + Local Exposure
}


def evaluate_budget(args: argparse.Namespace) -> dict:
    total_ms = 1000.0 / args.fps
    lookdev_share = DIMENSION_LOOKDEV_SHARE[args.dimension]
    lookdev_budget_ms = total_ms * lookdev_share
    mult = PLATFORM_MULTIPLIERS[args.platform]

    selected = {
        "GI": args.gi,
        "Shadows": args.shadows,
        "AO": args.ao,
        "Reflections": args.reflections,
        "AA/Upscaling": args.aa,
        "Post-Processing": args.post,
    }

    breakdown = {}
    estimated_total = 0.0
    for category, feat_key in selected.items():
        base = FEATURE_COSTS_MS[feat_key]
        scaled = round(base * mult, 2)
        breakdown[category] = {"feature": feat_key, "base_ms": base, "estimated_ms": scaled}
        estimated_total += scaled

    estimated_total = round(estimated_total, 2)
    margin_ms = round(lookdev_budget_ms - estimated_total, 2)
    status = "OK" if margin_ms >= 0 else "OVER_BUDGET"

    warnings = []
    if args.dimension == "2d" and any(
        k in (args.gi, args.shadows, args.reflections)
        for k in ("gi_lumen_std", "gi_lumen_hwrt", "gi_pathtracing", "shadow_vsm", "shadow_rt", "refl_ssr", "refl_rt")
    ):
        warnings.append("3D Lumen/VSM/SSR/RT selected for a 2D game — remove per tools/lookdev-game-type-filter.md.")

    if args.platform == "vr" and args.aa in ("aa_taa", "aa_tsr_dlss_fsr"):
        warnings.append("TAA/TSR introduces temporal blur and eye strain in VR — prefer Forward+ & 4x MSAA.")

    if args.platform in ("mobile", "handheld") and any(
        k in (args.gi, args.shadows, args.reflections)
        for k in ("gi_lumen_hwrt", "gi_pathtracing", "shadow_rt", "refl_rt")
    ):
        warnings.append(f"HWRT/Path Tracing is out of budget on {args.platform} — fall back to Baked/Probes or low-ray GI.")

    if status == "OVER_BUDGET":
        warnings.append(
            f"LookDev budget exceeded by {abs(margin_ms):.2f} ms! Triggers performance-qa-auditor VETO. "
            "Recommendation: tier down GI (Lumen Std -> Lumen Low / DDGI / Baked), cap SSR roughness to 0.4, or enable Dynamic Resolution."
        )

    return {
        "profile": {
            "dimension": args.dimension,
            "platform": args.platform,
            "target_fps": args.fps,
            "total_frame_budget_ms": round(total_ms, 2),
            "lookdev_budget_ms": round(lookdev_budget_ms, 2),
            "platform_cost_multiplier": mult,
        },
        "breakdown": breakdown,
        "estimated_lookdev_ms": estimated_total,
        "margin_ms": margin_ms,
        "status": status,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="LookDev & Lighting GPU Frame Budget Calculator"
    )
    parser.add_argument("--fps", type=int, default=60, choices=[30, 60, 90, 120, 144], help="Target FPS (default: 60)")
    parser.add_argument("--dimension", default="3d", choices=["2d", "2.5d", "3d"], help="Game dimension")
    parser.add_argument("--platform", default="console", choices=list(PLATFORM_MULTIPLIERS.keys()), help="Target platform")
    parser.add_argument("--gi", default="gi_lumen_std", choices=[k for k in FEATURE_COSTS_MS if k.startswith("gi_")])
    parser.add_argument("--shadows", default="shadow_vsm", choices=[k for k in FEATURE_COSTS_MS if k.startswith("shadow_")])
    parser.add_argument("--ao", default="ao_gtao", choices=[k for k in FEATURE_COSTS_MS if k.startswith("ao_")])
    parser.add_argument("--reflections", default="refl_ssr", choices=[k for k in FEATURE_COSTS_MS if k.startswith("refl_")])
    parser.add_argument("--aa", default="aa_tsr_dlss_fsr", choices=[k for k in FEATURE_COSTS_MS if k.startswith("aa_")])
    parser.add_argument("--post", default="post_basic", choices=[k for k in FEATURE_COSTS_MS if k.startswith("post_")])
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    args = parser.parse_args()

    result = evaluate_budget(args)
    if args.json:
        print(json.dumps(result, indent=2))
        return 0

    p = result["profile"]
    print("=== LOOKDEV & LIGHTING FRAME BUDGET REPORT ===")
    print(f"Profile        : {p['dimension'].upper()} | {p['platform']} | {p['target_fps']} FPS")
    print(f"Total Budget   : {p['total_frame_budget_ms']:.2f} ms  (LookDev Share: {p['lookdev_budget_ms']:.2f} ms)")
    print("-" * 52)
    for cat, info in result["breakdown"].items():
        print(f"  {cat:<16}: {info['feature']:<18} -> {info['estimated_ms']:>5.2f} ms")
    print("-" * 52)
    print(f"Estimated Total: {result['estimated_lookdev_ms']:.2f} ms | Headroom: {result['margin_ms']:+.2f} ms | Status: {result['status']}")
    if result["warnings"]:
        print("\nWARNINGS:")
        for w in result["warnings"]:
            print(f"  [!] {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
