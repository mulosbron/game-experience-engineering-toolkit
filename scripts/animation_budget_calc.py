#!/usr/bin/env python3
"""
animation_budget_calc.py — Character & Animation Budget Calculator
game-experience-engineering-toolkit / character-animation-lead

Estimates Game Thread / GPU animation cost, recommended bone/LOD limits,
and URO (Update Rate Optimization) thresholds based on target platform,
FPS, hero/NPC counts, and active subsystems (Motion Matching, Groom
Strand Hair, Chaos Cloth, Active Ragdolls).
"""

import argparse
import json
import sys


PLATFORM_PROFILES = {
    "high_pc": {
        "label": "High-End PC (RTX 4070+)",
        "anim_budget_share": 0.14,  # 14% of total frame time allocated to animation/physics
        "hero_bones": 180,
        "npc_bones_lod0": 75,
        "npc_bones_lod2": 32,
        "skin_weights_hero": "4-8 (DQS / Twist)",
        "skin_weights_npc": "4 (LOD2: 2)",
        "groom_cost_ms": 1.35,
        "hair_cards_cost_ms": 0.25,
        "cloth_cost_ms": 0.45,
        "mm_cost_ms": 0.35,
        "npc_eval_ms": 0.055,
        "ragdoll_cost_ms": 0.18,
        "max_concurrent_ragdolls": 12,
    },
    "console": {
        "label": "PS5 / Xbox Series X",
        "anim_budget_share": 0.14,
        "hero_bones": 150,
        "npc_bones_lod0": 65,
        "npc_bones_lod2": 28,
        "skin_weights_hero": "4 (Twist / Corrective)",
        "skin_weights_npc": "4 (LOD2: 2)",
        "groom_cost_ms": 1.75,
        "hair_cards_cost_ms": 0.30,
        "cloth_cost_ms": 0.55,
        "mm_cost_ms": 0.42,
        "npc_eval_ms": 0.070,
        "ragdoll_cost_ms": 0.22,
        "max_concurrent_ragdolls": 8,
    },
    "handheld": {
        "label": "Mid PC / Handheld (Steam Deck / Switch 2)",
        "anim_budget_share": 0.13,
        "hero_bones": 100,
        "npc_bones_lod0": 48,
        "npc_bones_lod2": 22,
        "skin_weights_hero": "4",
        "skin_weights_npc": "2",
        "groom_cost_ms": 3.80,
        "hair_cards_cost_ms": 0.45,
        "cloth_cost_ms": 0.90,
        "mm_cost_ms": 0.65,
        "npc_eval_ms": 0.115,
        "ragdoll_cost_ms": 0.35,
        "max_concurrent_ragdolls": 4,
    },
    "mobile": {
        "label": "Mobile (iOS / Android)",
        "anim_budget_share": 0.12,
        "hero_bones": 65,
        "npc_bones_lod0": 32,
        "npc_bones_lod2": 16,
        "skin_weights_hero": "2-4",
        "skin_weights_npc": "1-2",
        "groom_cost_ms": 6.50,
        "hair_cards_cost_ms": 0.60,
        "cloth_cost_ms": 1.60,
        "mm_cost_ms": 1.10,
        "npc_eval_ms": 0.180,
        "ragdoll_cost_ms": 0.60,
        "max_concurrent_ragdolls": 2,
    },
}


def calculate_budget(
    platform: str,
    fps: int,
    heroes: int,
    npcs: int,
    groom: bool,
    cloth: bool,
    motion_matching: bool,
    active_ragdolls: int,
    uro: bool,
) -> dict:
    p = PLATFORM_PROFILES[platform]
    frame_ms = 1000.0 / fps
    anim_budget_ms = frame_ms * p["anim_budget_share"]

    # Base hero skeleton + IK evaluation
    hero_base_ms = heroes * (0.28 if platform in ("high_pc", "console") else 0.45)
    mm_ms = (heroes * p["mm_cost_ms"]) if motion_matching else 0.0
    hair_ms = heroes * (p["groom_cost_ms"] if groom else p["hair_cards_cost_ms"])
    cloth_ms = (heroes * p["cloth_cost_ms"]) if cloth else 0.0

    # URO reduces average distant NPC tick cost by ~45%
    uro_factor = 0.55 if uro else 1.0
    npc_ms = npcs * p["npc_eval_ms"] * uro_factor
    ragdoll_ms = active_ragdolls * p["ragdoll_cost_ms"]

    total_est_ms = hero_base_ms + mm_ms + hair_ms + cloth_ms + npc_ms + ragdoll_ms
    utilization_pct = (total_est_ms / anim_budget_ms) * 100.0

    warnings = []
    if groom and platform in ("handheld", "mobile"):
        warnings.append(
            "CRITICAL: Groom Strand Hair blows budget on Handheld/Mobile; switch to Hair Cards (Alpha Clip)."
        )
    if motion_matching and platform == "mobile":
        warnings.append(
            "WARNING: Prefer lightweight State Machine + 1D/2D Blend Space over Motion Matching on Mobile."
        )
    if cloth and platform == "mobile":
        warnings.append(
            "WARNING: Replace real-time Chaos/Cloth with a 3-5 bone spring chain or baked animation on Mobile."
        )
    if active_ragdolls > p["max_concurrent_ragdolls"]:
        warnings.append(
            f"WARNING: Concurrent ragdolls ({active_ragdolls}) exceed platform cap ({p['max_concurrent_ragdolls']}); enforce sleep/freeze thresholds."
        )
    if npcs >= 10 and not uro:
        warnings.append(
            "RECOMMENDATION: URO / CullUpdateTransforms is OFF with 10+ NPCs; enabling it cuts NPC anim cost by ~45%."
        )
    if utilization_pct > 100.0:
        warnings.append(
            f"OVER BUDGET: Estimated cost ({total_est_ms:.2f} ms) exceeds animation share ({anim_budget_ms:.2f} ms) by {utilization_pct - 100:.1f}%."
        )

    status = "PASS" if utilization_pct <= 85.0 and not any(w.startswith("CRITICAL") for w in warnings) else (
        "WARNING" if utilization_pct <= 105.0 and not any(w.startswith("CRITICAL") for w in warnings) else "FAIL"
    )

    return {
        "platform": p["label"],
        "target_fps": fps,
        "frame_budget_ms": round(frame_ms, 2),
        "anim_budget_ms": round(anim_budget_ms, 2),
        "estimated_ms": {
            "hero_base": round(hero_base_ms, 2),
            "motion_matching": round(mm_ms, 2),
            "hair": round(hair_ms, 2),
            "cloth": round(cloth_ms, 2),
            "npcs": round(npc_ms, 2),
            "active_ragdolls": round(ragdoll_ms, 2),
            "total": round(total_est_ms, 2),
        },
        "utilization_pct": round(utilization_pct, 1),
        "status": status,
        "recommended_limits": {
            "hero_max_bones": p["hero_bones"],
            "npc_lod0_max_bones": p["npc_bones_lod0"],
            "npc_lod2_max_bones": p["npc_bones_lod2"],
            "skin_weights_hero": p["skin_weights_hero"],
            "skin_weights_npc": p["skin_weights_npc"],
            "max_concurrent_ragdolls": p["max_concurrent_ragdolls"],
            "uro_enabled": uro,
        },
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Platform/FPS budget calculator for character & animation systems."
    )
    parser.add_argument(
        "--platform",
        choices=list(PLATFORM_PROFILES.keys()),
        default="console",
        help="Target hardware profile (default: console)",
    )
    parser.add_argument("--fps", type=int, default=60, choices=[30, 60, 90, 120], help="Target FPS")
    parser.add_argument("--heroes", type=int, default=1, help="Concurrent hero characters on screen")
    parser.add_argument("--npcs", type=int, default=12, help="Concurrent NPCs on screen")
    parser.add_argument("--groom", action="store_true", help="Groom / Strand Hair enabled")
    parser.add_argument("--cloth", action="store_true", help="Real-time Chaos/Cloth simulation enabled")
    parser.add_argument("--motion-matching", action="store_true", help="Motion Matching (GASP) enabled")
    parser.add_argument("--active-ragdolls", type=int, default=2, help="Concurrent active ragdolls")
    parser.add_argument("--no-uro", action="store_true", help="Assume URO / Animation Culling is disabled")
    parser.add_argument("--json", action="store_true", help="Output result as JSON")

    args = parser.parse_args()
    result = calculate_budget(
        platform=args.platform,
        fps=args.fps,
        heroes=max(1, args.heroes),
        npcs=max(0, args.npcs),
        groom=args.groom,
        cloth=args.cloth,
        motion_matching=args.motion_matching,
        active_ragdolls=max(0, args.active_ragdolls),
        uro=not args.no_uro,
    )

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    est = result["estimated_ms"]
    lim = result["recommended_limits"]
    print("=== Character & Animation Budget Report ===")
    print(f"Platform         : {result['platform']}")
    print(f"Target FPS       : {result['target_fps']} FPS (Total Frame: {result['frame_budget_ms']} ms)")
    print(f"Animation Budget : {result['anim_budget_ms']} ms")
    print(f"Estimated Total  : {est['total']} ms ({result['utilization_pct']}% utilization) -> [{result['status']}]")
    print("\n--- Cost Breakdown (ms) ---")
    print(f"  Hero Base + IK   : {est['hero_base']} ms")
    print(f"  Motion Matching  : {est['motion_matching']} ms")
    print(f"  Hair (Groom/Card): {est['hair']} ms")
    print(f"  Cloth Simulation : {est['cloth']} ms")
    print(f"  NPCs ({args.npcs} count)  : {est['npcs']} ms (URO: {'Enabled' if lim['uro_enabled'] else 'Disabled'})")
    print(f"  Active Ragdolls  : {est['active_ragdolls']} ms")
    print("\n--- Recommended Bone & Skinning Limits ---")
    print(f"  Hero Max Bones   : {lim['hero_max_bones']} | Weights: {lim['skin_weights_hero']}")
    print(f"  NPC LOD0 / LOD2  : {lim['npc_lod0_max_bones']} / {lim['npc_lod2_max_bones']} bones | Weights: {lim['skin_weights_npc']}")
    print(f"  Max Ragdolls     : {lim['max_concurrent_ragdolls']} concurrent")

    if result["warnings"]:
        print("\n--- Warnings & Interventions ---")
        for w in result["warnings"]:
            print(f"  * {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
