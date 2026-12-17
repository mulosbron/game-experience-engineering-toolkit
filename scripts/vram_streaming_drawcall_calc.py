#!/usr/bin/env python3
"""
vram_streaming_drawcall_calc.py — Performance & QA Auditor CLI
Audits Texture Streaming Pool / VRAM budgets (applying the Albedo 1x / Normal 0.5x /
Roughness 0.25x rule + Power-of-Two check), Draw Call / SetPass headroom, Render Graph
Transient Resource Aliasing savings, and VRS (Intel VALAR) shading-bound savings.
"""

import argparse
import json
import sys
from typing import Dict, Any, List


PLATFORM_CAPS = {
    "high-pc": {"vram_gb": 12.0, "pool_cap_mib": 4000, "rt_cap_mib": 1000, "draw_cap": 3500, "setpass_cap": 800},
    "console": {"vram_gb": 16.0, "pool_cap_mib": 3200, "rt_cap_mib": 600, "draw_cap": 2500, "setpass_cap": 600},
    "handheld": {"vram_gb": 8.0, "pool_cap_mib": 1600, "rt_cap_mib": 400, "draw_cap": 1500, "setpass_cap": 350},
    "mobile": {"vram_gb": 4.0, "pool_cap_mib": 600, "rt_cap_mib": 150, "draw_cap": 300, "setpass_cap": 120},
}


def bc_texture_mib(res: int, bpp: float, has_mips: bool = True) -> float:
    """Estimate compressed texture size in MiB (BC7/BC5=1.0 B/px, BC1/BC4=0.5 B/px)."""
    base_bytes = (res * res) * bpp
    mip_factor = 1.3333 if has_mips else 1.0
    return (base_bytes * mip_factor) / (1024.0 * 1024.0)


def analyze_resources(
    platform: str,
    material_sets: int,
    albedo_res: int,
    normal_res: int,
    roughness_res: int,
    pool_size_mib: int,
    non_pot_count: int = 0,
    draw_calls: int = 0,
    setpass_calls: int = 0,
    static_switches: int = 0,
    rt_unaliased_mib: float = 0.0,
    render_graph_aliasing: bool = True,
    pixel_shader_ms: float = 0.0,
    vrs_mode: str = "off",
) -> Dict[str, Any]:
    cap = PLATFORM_CAPS[platform]
    veto_reasons: List[str] = []
    warnings: List[str] = []

    albedo_mib = material_sets * bc_texture_mib(albedo_res, 1.0)
    normal_mib = material_sets * bc_texture_mib(normal_res, 1.0)
    rough_mib = material_sets * bc_texture_mib(roughness_res, 0.5)
    required_pool_mib = round(albedo_mib + normal_mib + rough_mib, 1)

    opt_normal_res = max(256, albedo_res // 2)
    opt_rough_res = max(256, albedo_res // 4)
    opt_pool_mib = round(
        material_sets * (
            bc_texture_mib(albedo_res, 1.0)
            + bc_texture_mib(opt_normal_res, 1.0)
            + bc_texture_mib(opt_rough_res, 0.5)
        ),
        1,
    )
    potential_vram_savings_mib = round(max(0.0, required_pool_mib - opt_pool_mib), 1)
    pool_usage_pct = round((required_pool_mib / pool_size_mib) * 100.0, 1) if pool_size_mib > 0 else 999.0

    if pool_size_mib > cap["pool_cap_mib"]:
        veto_reasons.append(
            f"r.Streaming.PoolSize ({pool_size_mib} MiB) exceeds the {platform} platform cap ({cap['pool_cap_mib']} MiB) — OOM crash risk!"
        )
    if pool_usage_pct > 100.0:
        veto_reasons.append(
            f"Required Texture Pool ({required_pool_mib:.1f} MiB) is {pool_usage_pct:.1f}% of configured pool (> 100%) — mip-drop blurriness will occur."
        )
    if non_pot_count > 0:
        veto_reasons.append(
            f"{non_pot_count} Non-Power-of-Two (non-PoT) world textures detected — disables mipmaps and streaming."
        )
    if normal_res > opt_normal_res or roughness_res > opt_rough_res:
        warnings.append(
            f"Applying the Albedo 1x / Normal 0.5x / Roughness 0.25x rule ({albedo_res}/{opt_normal_res}/{opt_rough_res}) "
            f"can reclaim approximately {potential_vram_savings_mib:.1f} MiB of VRAM."
        )

    if draw_calls > cap["draw_cap"]:
        veto_reasons.append(
            f"Draw Call count ({draw_calls}) exceeds {platform} cap ({cap['draw_cap']}) — use Instancing / HLOD / GPU Resident Drawer."
        )
    if setpass_calls > cap["setpass_cap"]:
        veto_reasons.append(
            f"SetPass count ({setpass_calls}) exceeds {platform} cap ({cap['setpass_cap']}) — verify SRP Batcher and prune shader keyword splits."
        )

    permutations = 2 ** static_switches if static_switches > 0 else 1
    if static_switches >= 8:
        veto_reasons.append(
            f"Master Material has {static_switches} Static Switches = {permutations} permutations — PSO compilation & RAM explosion!"
        )
    elif static_switches >= 5:
        warnings.append(
            f"{static_switches} Static Switches ({permutations} permutations) — convert non-critical switches to runtime parameters."
        )

    aliased_rt_mib = round(rt_unaliased_mib * 0.48, 1) if render_graph_aliasing else round(rt_unaliased_mib, 1)
    rt_savings_mib = round(rt_unaliased_mib - aliased_rt_mib, 1)
    if aliased_rt_mib > cap["rt_cap_mib"]:
        veto_reasons.append(
            f"Render Target VRAM ({aliased_rt_mib:.1f} MiB) exceeds {platform} cap ({cap['rt_cap_mib']} MiB)."
        )

    vrs_factors = {"off": 0.0, "standard": 0.14, "aggressive": 0.22, "valar-xess-perf": 0.32}
    vrs_cut = vrs_factors[vrs_mode]
    vrs_saved_ms = round(pixel_shader_ms * vrs_cut, 2)
    vrs_after_ms = round(pixel_shader_ms - vrs_saved_ms, 2)
    if vrs_mode != "off":
        warnings.append(
            "VRS enabled: ensure HUD/UI is strictly excluded and alpha-tested foliage (discard) uses a Pass-Through VRS Combiner."
        )

    if veto_reasons:
        verdict = "VETO (BLOCK)"
    elif warnings:
        verdict = "CONDITIONAL (WARN)"
    else:
        verdict = "APPROVED (PASS)"

    return {
        "platform": platform,
        "verdict": verdict,
        "texture_streaming": {
            "material_sets": material_sets,
            "resolutions": {"albedo": albedo_res, "normal": normal_res, "roughness": roughness_res},
            "required_pool_mib": required_pool_mib,
            "configured_pool_mib": pool_size_mib,
            "platform_pool_cap_mib": cap["pool_cap_mib"],
            "pool_usage_pct": pool_usage_pct,
            "optimal_1x_05x_025x_pool_mib": opt_pool_mib,
            "potential_vram_savings_mib": potential_vram_savings_mib,
            "non_pot_count": non_pot_count,
        },
        "batching": {
            "draw_calls": draw_calls,
            "draw_cap": cap["draw_cap"],
            "setpass_calls": setpass_calls,
            "setpass_cap": cap["setpass_cap"],
        },
        "shader_pso": {
            "static_switches": static_switches,
            "estimated_permutations": permutations,
        },
        "render_graph_rt": {
            "unaliased_mib": rt_unaliased_mib,
            "effective_rt_mib": aliased_rt_mib,
            "aliasing_savings_mib": rt_savings_mib,
            "rt_cap_mib": cap["rt_cap_mib"],
        },
        "vrs_estimate": {
            "mode": vrs_mode,
            "pixel_shader_before_ms": pixel_shader_ms,
            "pixel_shader_after_ms": vrs_after_ms,
            "estimated_savings_ms": vrs_saved_ms,
        },
        "veto_reasons": veto_reasons,
        "warnings": warnings,
    }


def print_human_report(res: Dict[str, Any]) -> None:
    ts = res["texture_streaming"]
    bt = res["batching"]
    rg = res["render_graph_rt"]
    vrs = res["vrs_estimate"]
    print(f"=== VRAM, STREAMING, DRAW CALL & VRS AUDITOR ({res['platform'].upper()}) ===")
    print(f"Verdict              : {res['verdict']}")
    print(
        f"Texture Pool         : {ts['required_pool_mib']:.1f} / {ts['configured_pool_mib']} MiB "
        f"({ts['pool_usage_pct']:.1f}%) | Platform Cap: {ts['platform_pool_cap_mib']} MiB"
    )
    print(
        f"1x/0.5x/0.25x Target : {ts['optimal_1x_05x_025x_pool_mib']:.1f} MiB "
        f"(Potential Savings: -{ts['potential_vram_savings_mib']:.1f} MiB)"
    )
    print(
        f"Draw / SetPass       : {bt['draw_calls']} / {bt['draw_cap']} Draw | "
        f"{bt['setpass_calls']} / {bt['setpass_cap']} SetPass"
    )
    print(
        f"Static Switches      : {res['shader_pso']['static_switches']} switches -> "
        f"{res['shader_pso']['estimated_permutations']} PSO permutations"
    )
    if rg["unaliased_mib"] > 0:
        print(
            f"Render Graph RT VRAM : {rg['effective_rt_mib']:.1f} MiB "
            f"(Aliasing Savings: -{rg['aliasing_savings_mib']:.1f} MiB, Cap: {rg['rt_cap_mib']} MiB)"
        )
    if vrs["pixel_shader_before_ms"] > 0:
        print(
            f"VRS ({vrs['mode']:<15}): {vrs['pixel_shader_before_ms']:.2f} ms -> "
            f"{vrs['pixel_shader_after_ms']:.2f} ms (Savings: -{vrs['estimated_savings_ms']:.2f} ms)"
        )
    if res["veto_reasons"]:
        print("\n[!] VETO REASONS:")
        for r in res["veto_reasons"]:
            print(f"  * {r}")
    if res["warnings"]:
        print("\n[~] WARNINGS:")
        for w in res["warnings"]:
            print(f"  * {w}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="VRAM Texture Streaming Pool, Draw Call, PSO Permutations, Render Graph Aliasing & VRS Calculator."
    )
    parser.add_argument("--platform", choices=["high-pc", "console", "handheld", "mobile"], default="handheld")
    parser.add_argument("--material-sets", type=int, default=80, help="Number of active PBR material sets in view")
    parser.add_argument("--albedo-res", type=int, default=2048, help="Albedo resolution (e.g. 1024, 2048, 4096)")
    parser.add_argument("--normal-res", type=int, default=2048, help="Normal map resolution")
    parser.add_argument("--roughness-res", type=int, default=2048, help="Roughness/ORM mask resolution")
    parser.add_argument("--pool-size-mib", type=int, default=1500, help="Configured r.Streaming.PoolSize in MiB")
    parser.add_argument("--non-pot-count", type=int, default=0, help="Number of non-Power-of-Two world textures")
    parser.add_argument("--draw-calls", type=int, default=1200, help="Measured frame draw calls")
    parser.add_argument("--setpass-calls", type=int, default=280, help="Measured frame SetPass calls")
    parser.add_argument("--static-switches", type=int, default=3, help="Static Switch count in Master Material")
    parser.add_argument("--rt-unaliased-mib", type=float, default=650.0, help="Unaliased Render Target VRAM in MiB")
    parser.add_argument("--no-aliasing", action="store_true", help="Disable Render Graph transient resource aliasing")
    parser.add_argument("--pixel-shader-ms", type=float, default=0.0, help="Shading-bound pixel pass duration in ms")
    parser.add_argument("--vrs-mode", choices=["off", "standard", "aggressive", "valar-xess-perf"], default="off")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")

    args = parser.parse_args()
    result = analyze_resources(
        platform=args.platform,
        material_sets=args.material_sets,
        albedo_res=args.albedo_res,
        normal_res=args.normal_res,
        roughness_res=args.roughness_res,
        pool_size_mib=args.pool_size_mib,
        non_pot_count=args.non_pot_count,
        draw_calls=args.draw_calls,
        setpass_calls=args.setpass_calls,
        static_switches=args.static_switches,
        rt_unaliased_mib=args.rt_unaliased_mib,
        render_graph_aliasing=not args.no_aliasing,
        pixel_shader_ms=args.pixel_shader_ms,
        vrs_mode=args.vrs_mode,
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_human_report(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
