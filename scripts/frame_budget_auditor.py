#!/usr/bin/env python3
"""
frame_budget_auditor.py — Performance & QA Auditor CLI
Calculates frame time budgets (30/60/90/120 FPS), isolates CPU/Render/RHI/GPU
bottlenecks (using max-thread parallel model, never naive sum), audits 5 peer
agents' GPU/CPU pass budgets, and issues PASS / WARN / VETO decisions.
"""

import argparse
import json
import sys
from typing import Dict, Any, List


FPS_TARGETS = {
    30: {"frame_ms": 33.33, "cpu_cap": 28.0, "gpu_cap": 30.0, "p1_low_ms": 37.0, "transparent_cap": 4.5},
    60: {"frame_ms": 16.67, "cpu_cap": 14.0, "gpu_cap": 15.0, "p1_low_ms": 18.2, "transparent_cap": 2.5},
    90: {"frame_ms": 11.11, "cpu_cap": 9.2, "gpu_cap": 9.8, "p1_low_ms": 11.4, "transparent_cap": 1.5},
    120: {"frame_ms": 8.33, "cpu_cap": 7.0, "gpu_cap": 7.5, "p1_low_ms": 9.1, "transparent_cap": 1.0},
}

AGENT_SHARES = {
    "lookdev-lighting-director": {"label": "Lighting, Shadows & Post-Process", "share": 0.36},
    "environment-tech-artist": {"label": "BasePass, Geometry, Foliage & Water", "share": 0.28},
    "character-animation-lead": {"label": "Skinning, Hair, Cloth & Crowd", "share": 0.14},
    "gameplay-feel-vfx": {"label": "Transparent VFX, Particles & Physics", "share": 0.14},
    "audio-immersion-architect": {"label": "Audio DSP, Reverb & Occlusion (CPU)", "share": 0.08},
}


def audit_frame_budget(
    target_fps: int,
    game_ms: float,
    draw_ms: float,
    gpu_busy_ms: float,
    gpu_wait_ms: float = 0.0,
    gpu_idle_ms: float = 0.0,
    p1_low_ms: float = 0.0,
    transparent_ms: float = 0.0,
    pso_max_hitch_ms: float = 0.0,
    lighting_ms: float = 0.0,
    env_ms: float = 0.0,
    char_ms: float = 0.0,
    audio_cpu_ms: float = 0.0,
    editor_capture: bool = False,
) -> Dict[str, Any]:
    spec = FPS_TARGETS[target_fps]
    budget_ms = spec["frame_ms"]

    effective_frame_ms = max(game_ms, draw_ms, gpu_busy_ms)
    effective_fps = round(1000.0 / effective_frame_ms, 1) if effective_frame_ms > 0 else 0.0
    headroom_ms = round(budget_ms - effective_frame_ms, 2)

    stages = {
        "Game Thread (CPU)": game_ms,
        "Render / Draw Thread (CPU)": draw_ms,
        "GPU (Busy Union)": gpu_busy_ms,
    }
    bottleneck = max(stages, key=stages.get)

    veto_reasons: List[str] = []
    warnings: List[str] = []

    if editor_capture:
        veto_reasons.append(
            "Capture was taken inside the Editor (INVALID). Re-profile in a Packaged/Standalone build with VSync=0."
        )

    if effective_frame_ms > budget_ms:
        veto_reasons.append(
            f"Effective frame time ({effective_frame_ms:.2f} ms) exceeds the {target_fps} FPS budget ({budget_ms:.2f} ms) "
            f"by {effective_frame_ms - budget_ms:.2f} ms. Primary bottleneck: {bottleneck}."
        )
    elif effective_frame_ms > spec["gpu_cap"]:
        warnings.append(
            f"Tight safety headroom: {effective_frame_ms:.2f} ms (recommended cap <= {spec['gpu_cap']:.2f} ms)."
        )

    if p1_low_ms > 0 and p1_low_ms > spec["p1_low_ms"]:
        veto_reasons.append(
            f"1% Low frame time ({p1_low_ms:.2f} ms) exceeds acceptance ceiling ({spec['p1_low_ms']:.2f} ms) — frame spikes detected."
        )

    if pso_max_hitch_ms >= 33.0:
        veto_reasons.append(
            f"PSO / Shader compilation hitch detected ({pso_max_hitch_ms:.1f} ms >= 33 ms). "
            "PSO Precaching + cold cache verification (-clearPSODriverCache) required."
        )

    if gpu_idle_ms > 1.5 and gpu_busy_ms < max(game_ms, draw_ms):
        warnings.append(
            f"High GPU Idle time ({gpu_idle_ms:.2f} ms) — GPU is starved by CPU (CPU-bound). Optimize {bottleneck} first."
        )

    if gpu_wait_ms > 1.0:
        warnings.append(
            f"High cross-queue GPU Wait time ({gpu_wait_ms:.2f} ms) — inspect Async Compute fence synchronization in Unreal Insights/RenderDoc."
        )

    agent_allocations: Dict[str, Dict[str, Any]] = {}
    measured_map = {
        "lookdev-lighting-director": lighting_ms,
        "environment-tech-artist": env_ms,
        "character-animation-lead": char_ms,
        "gameplay-feel-vfx": transparent_ms,
        "audio-immersion-architect": audio_cpu_ms,
    }

    for agent, info in AGENT_SHARES.items():
        if agent == "audio-immersion-architect":
            cap = round(min(1.5, spec["cpu_cap"] * 0.12), 2)
        elif agent == "gameplay-feel-vfx":
            cap = spec["transparent_cap"]
        else:
            cap = round(spec["gpu_cap"] * info["share"], 2)

        measured = measured_map[agent]
        status = "OK"
        if measured > 0:
            if measured > cap:
                status = "VETO"
                veto_reasons.append(
                    f"[{agent}] measured time ({measured:.2f} ms) exceeds allocated cap ({cap:.2f} ms)."
                )
            elif measured > cap * 0.85:
                status = "WARN"
                warnings.append(
                    f"[{agent}] measured time ({measured:.2f} ms) is near its cap ({cap:.2f} ms)."
                )

        agent_allocations[agent] = {
            "scope": info["label"],
            "budget_cap_ms": cap,
            "measured_ms": measured if measured > 0 else None,
            "status": status if measured > 0 else "ALLOCATED",
        }

    if veto_reasons:
        verdict = "VETO (BLOCK)"
    elif warnings:
        verdict = "CONDITIONAL (WARN)"
    else:
        verdict = "APPROVED (PASS)"

    return {
        "target_fps": target_fps,
        "frame_budget_ms": budget_ms,
        "threads_ms": {
            "game_thread": game_ms,
            "draw_render_thread": draw_ms,
            "gpu_busy_union": gpu_busy_ms,
            "gpu_wait": gpu_wait_ms,
            "gpu_idle": gpu_idle_ms,
        },
        "effective_frame_ms": round(effective_frame_ms, 2),
        "effective_fps": effective_fps,
        "headroom_ms": headroom_ms,
        "primary_bottleneck": bottleneck,
        "verdict": verdict,
        "veto_reasons": veto_reasons,
        "warnings": warnings,
        "agent_budgets": agent_allocations,
    }


def print_human_report(res: Dict[str, Any]) -> None:
    print(f"=== FRAME BUDGET AUDITOR ({res['target_fps']} FPS = {res['frame_budget_ms']:.2f} ms) ===")
    print(f"Verdict            : {res['verdict']}")
    print(f"Effective Frame    : {res['effective_frame_ms']:.2f} ms (~{res['effective_fps']:.1f} FPS) | Headroom: {res['headroom_ms']:+.2f} ms")
    print(f"Primary Bottleneck : {res['primary_bottleneck']}")
    t = res["threads_ms"]
    print(
        f"Thread Breakdown   : Game={t['game_thread']:.2f} ms | Draw={t['draw_render_thread']:.2f} ms | "
        f"GPU Busy={t['gpu_busy_union']:.2f} ms (Wait={t['gpu_wait']:.2f}, Idle={t['gpu_idle']:.2f})"
    )
    print("\n--- 5-Agent Budget Allocation ---")
    for agent, data in res["agent_budgets"].items():
        meas = f"{data['measured_ms']:.2f} ms" if data["measured_ms"] is not None else "--"
        print(f"  - {agent:<28} | Cap: {data['budget_cap_ms']:>5.2f} ms | Measured: {meas:<8} | Status: {data['status']}")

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
        description="Frame Budget & 5-Agent Veto Auditor (30/60/90/120 FPS)."
    )
    parser.add_argument("--target-fps", type=int, choices=[30, 60, 90, 120], default=60)
    parser.add_argument("--game-ms", type=float, required=True, help="Game Thread duration in ms")
    parser.add_argument("--draw-ms", type=float, required=True, help="Render/Draw Thread duration in ms")
    parser.add_argument("--gpu-busy-ms", type=float, required=True, help="GPU Busy (union across queues) in ms")
    parser.add_argument("--gpu-wait-ms", type=float, default=0.0, help="GPU cross-queue Wait time in ms")
    parser.add_argument("--gpu-idle-ms", type=float, default=0.0, help="GPU Idle time waiting on CPU in ms")
    parser.add_argument("--p1-low-ms", type=float, default=0.0, help="1%% Low frame time in ms")
    parser.add_argument("--transparent-ms", type=float, default=0.0, help="Transparent VFX/Particle pass in ms")
    parser.add_argument("--pso-max-hitch-ms", type=float, default=0.0, help="Max PSO/Shader compile hitch in ms")
    parser.add_argument("--lighting-ms", type=float, default=0.0, help="Lighting/Shadow/Post-Process GPU ms")
    parser.add_argument("--env-ms", type=float, default=0.0, help="Environment/BasePass/Foliage/Water GPU ms")
    parser.add_argument("--char-ms", type=float, default=0.0, help="Character/Animation/Skinning ms")
    parser.add_argument("--audio-cpu-ms", type=float, default=0.0, help="Audio Thread/Occlusion CPU ms")
    parser.add_argument("--editor-capture", action="store_true", help="Flag if captured inside Editor (invalidates audit)")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")

    args = parser.parse_args()
    result = audit_frame_budget(
        target_fps=args.target_fps,
        game_ms=args.game_ms,
        draw_ms=args.draw_ms,
        gpu_busy_ms=args.gpu_busy_ms,
        gpu_wait_ms=args.gpu_wait_ms,
        gpu_idle_ms=args.gpu_idle_ms,
        p1_low_ms=args.p1_low_ms,
        transparent_ms=args.transparent_ms,
        pso_max_hitch_ms=args.pso_max_hitch_ms,
        lighting_ms=args.lighting_ms,
        env_ms=args.env_ms,
        char_ms=args.char_ms,
        audio_cpu_ms=args.audio_cpu_ms,
        editor_capture=args.editor_capture,
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_human_report(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
