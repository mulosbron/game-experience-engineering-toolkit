#!/usr/bin/env python3
"""
VFX, Fluid, Destruction & Physics Frame Budget Calculator
Part of game-experience-engineering-toolkit (agents/gameplay-feel-vfx.md)

Evaluates CPU/GPU particle counts, overdraw layers, 3D fluid grid voxel cost,
fracture/debris bodies, and physics tick budget against target platform limits,
and outputs concrete engine recommendations (Effect Types, Lightweight Emitters,
FS_SleepDisable_Generic / Jolt Model Swap, Raycast Vehicle damping).
"""

import argparse
import json
import math
import sys


PLATFORM_BUDGETS = {
    "mobile": {
        "max_cpu_particles": 250,
        "max_gpu_particles": 2000,
        "max_overdraw_layers": 2.5,
        "max_fluid_res": 0,
        "max_debris_bodies": 15,
        "vfx_ms_budget": 1.0,
        "physics_ms_budget": 1.2,
    },
    "handheld_switch": {
        "max_cpu_particles": 500,
        "max_gpu_particles": 10000,
        "max_overdraw_layers": 3.0,
        "max_fluid_res": 64,
        "max_debris_bodies": 25,
        "vfx_ms_budget": 1.5,
        "physics_ms_budget": 1.8,
    },
    "console_mid_pc": {
        "max_cpu_particles": 1000,
        "max_gpu_particles": 30000,
        "max_overdraw_layers": 4.0,
        "max_fluid_res": 128,
        "max_debris_bodies": 60,
        "vfx_ms_budget": 2.2,
        "physics_ms_budget": 2.5,
    },
    "high_end_pc": {
        "max_cpu_particles": 2500,
        "max_gpu_particles": 100000,
        "max_overdraw_layers": 5.0,
        "max_fluid_res": 192,
        "max_debris_bodies": 140,
        "vfx_ms_budget": 3.2,
        "physics_ms_budget": 4.0,
    },
}


def evaluate_budget(
    platform: str,
    target_fps: int,
    cpu_particles: int,
    gpu_particles: int,
    overdraw_layers: float,
    fluid_res: int,
    debris_bodies: int,
    vehicle_mass: float,
    spring_stiffness: float,
    damping_ratio: float,
) -> dict:
    b = PLATFORM_BUDGETS[platform]
    frame_budget_ms = 1000.0 / target_fps

    # Heuristic cost estimates (calibrated to Niagara/VFX Graph & Chaos/Jolt benchmarks)
    est_cpu_vfx_ms = (cpu_particles / 1000.0) * 1.15
    est_gpu_vfx_ms = (gpu_particles / 50000.0) * 0.85 + max(0.0, overdraw_layers - 2.0) * 0.38
    fluid_voxels = fluid_res ** 3 if fluid_res > 0 else 0
    est_fluid_ms = (fluid_voxels / (128 ** 3)) * 1.65 if fluid_res > 0 else 0.0
    est_physics_ms = 0.35 + (debris_bodies / 50.0) * 1.45

    total_vfx_ms = round(est_cpu_vfx_ms + est_gpu_vfx_ms + est_fluid_ms, 2)
    total_physics_ms = round(est_physics_ms, 2)
    combined_ms = round(total_vfx_ms + total_physics_ms, 2)

    # Raycast Vehicle critical damping: c = zeta * 2 * sqrt(m * k)
    vehicle_damping_c = damping_ratio * 2.0 * math.sqrt(vehicle_mass * spring_stiffness)

    issues = []
    actions = []

    if cpu_particles > b["max_cpu_particles"]:
        issues.append(f"CPU particles ({cpu_particles}) exceed platform cap ({b['max_cpu_particles']}).")
        actions.append(
            "Move non-collision particles to GPU Compute; use UE5 Lightweight Emitters / Niagara Data Channels or Unity Single-Shader Atlas for high-volume CPU VFX."
        )
    if gpu_particles > b["max_gpu_particles"]:
        issues.append(f"GPU particles ({gpu_particles}) exceed platform cap ({b['max_gpu_particles']}).")
        actions.append("Add Effect Type Max Distance + Per-Emitter Scalability Mode=Self + fx.Niagara.QualityLevel scaling.")
    if overdraw_layers > b["max_overdraw_layers"]:
        issues.append(f"Translucent overdraw ({overdraw_layers} layers) exceeds cap ({b['max_overdraw_layers']}).")
        actions.append("Reduce particle size/spawn rate, trim empty alpha borders with tight-cutout meshes, and tighten Soft Particle fade distance.")
    if fluid_res > b["max_fluid_res"]:
        if b["max_fluid_res"] == 0:
            issues.append(f"3D Fluid Grid ({fluid_res}^3) is unsupported on this platform ({platform}).")
            actions.append("Remove real-time 3D fluid; replace with baked Straight Alpha Flipbook (8x8) from Houdini FLIP/EmberGen.")
        else:
            issues.append(f"3D Fluid Grid ({fluid_res}^3 = {fluid_voxels:,} voxels) exceeds ceiling ({b['max_fluid_res']}^3).")
            actions.append(f"Keep Resolution Max Axis <= {b['max_fluid_res']}, use Resolution Multiplier, and set Pressure Solve Iterations=5-10.")
    if debris_bodies > b["max_debris_bodies"]:
        issues.append(f"Concurrent active fracture/debris bodies ({debris_bodies}) exceed cap ({b['max_debris_bodies']}).")
        actions.append(
            "In UE5 use FS_SleepDisable_Generic (Disable mode, vel threshold 2-5) + Pawn=Ignore; in Godot/Unity use Jolt Physics + Model Swapping + 5s queue_free()/pool return."
        )

    status = "PASS"
    if len(issues) >= 2 or total_vfx_ms > b["vfx_ms_budget"] * 1.35 or total_physics_ms > b["physics_ms_budget"] * 1.35:
        status = "VETO_RISK"
    elif issues or total_vfx_ms > b["vfx_ms_budget"] or total_physics_ms > b["physics_ms_budget"]:
        status = "WARN"

    return {
        "input": {
            "platform": platform,
            "target_fps": target_fps,
            "frame_budget_ms": round(frame_budget_ms, 2),
            "cpu_particles": cpu_particles,
            "gpu_particles": gpu_particles,
            "overdraw_layers": overdraw_layers,
            "fluid_res": fluid_res,
            "debris_bodies": debris_bodies,
        },
        "estimates_ms": {
            "cpu_vfx_ms": round(est_cpu_vfx_ms, 2),
            "gpu_vfx_ms": round(est_gpu_vfx_ms, 2),
            "fluid_ms": round(est_fluid_ms, 2),
            "total_vfx_ms": total_vfx_ms,
            "vfx_budget_ms": b["vfx_ms_budget"],
            "total_physics_ms": total_physics_ms,
            "physics_budget_ms": b["physics_ms_budget"],
            "combined_ms": combined_ms,
            "frame_share_pct": round((combined_ms / frame_budget_ms) * 100.0, 1),
        },
        "vehicle_suspension": {
            "mass_kg": vehicle_mass,
            "stiffness_k": spring_stiffness,
            "damping_ratio_zeta": damping_ratio,
            "damping_coeff_c": round(vehicle_damping_c, 2),
            "feel_profile": "arcade" if damping_ratio <= 0.2 else ("simcade" if damping_ratio <= 0.45 else "sim"),
        },
        "status": status,
        "issues": issues,
        "recommended_actions": actions,
    }


def print_report(res: dict) -> None:
    inp = res["input"]
    est = res["estimates_ms"]
    veh = res["vehicle_suspension"]
    print("=== VFX & PHYSICS BUDGET REPORT ===")
    print(
        f"Platform: {inp['platform']} | Target: {inp['target_fps']} FPS ({inp['frame_budget_ms']} ms) | Status: {res['status']}"
    )
    print("\n[1] Estimated Frame Cost")
    print(
        f"  - VFX Total     : {est['total_vfx_ms']} ms / {est['vfx_budget_ms']} ms "
        f"(CPU={est['cpu_vfx_ms']} ms, GPU+Overdraw={est['gpu_vfx_ms']} ms, Fluid={est['fluid_ms']} ms)"
    )
    print(f"  - Physics Total : {est['total_physics_ms']} ms / {est['physics_budget_ms']} ms (Debris={inp['debris_bodies']} bodies)")
    print(f"  - Combined Share: {est['combined_ms']} ms ({est['frame_share_pct']}% of total frame)")
    print("\n[2] Raycast Vehicle Suspension Calibration (c = zeta * 2 * sqrt(m * k))")
    print(
        f"  - Mass={veh['mass_kg']} kg, Spring k={veh['stiffness_k']}, zeta={veh['damping_ratio_zeta']} ({veh['feel_profile']}) "
        f"-> Damping c = {veh['damping_coeff_c']}"
    )
    if res["issues"]:
        print("\n[Budget Violations Detected]")
        for i in res["issues"]:
            print(f"  ! {i}")
        print("\n[Recommended Actions]")
        for a in res["recommended_actions"]:
            print(f"  -> {a}")
    else:
        print("\n[Result] All VFX and physics loads are within target platform budgets.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="VFX, Fluid, Destruction, and Physics Frame Budget Calculator"
    )
    parser.add_argument(
        "--platform",
        choices=sorted(PLATFORM_BUDGETS.keys()),
        default="console_mid_pc",
        help="Target platform profile",
    )
    parser.add_argument("--fps", type=int, default=60, help="Target FPS (default: 60)")
    parser.add_argument("--cpu-particles", type=int, default=600, help="Concurrent active CPU particles")
    parser.add_argument("--gpu-particles", type=int, default=20000, help="Concurrent active GPU particles")
    parser.add_argument("--overdraw", type=float, default=3.5, help="Average translucent overdraw layers")
    parser.add_argument("--fluid-res", type=int, default=0, help="3D Fluid Grid Max Axis (0 = disabled)")
    parser.add_argument("--debris", type=int, default=40, help="Concurrent active fracture/debris bodies")
    parser.add_argument("--vehicle-mass", type=float, default=1200.0, help="Vehicle mass (kg)")
    parser.add_argument("--spring-k", type=float, default=35000.0, help="Suspension spring stiffness (N/m)")
    parser.add_argument("--damping-zeta", type=float, default=0.30, help="Damping ratio zeta (0.1-1.0)")
    parser.add_argument("--json", action="store_true", help="Output result as JSON")
    args = parser.parse_args()

    if args.fps <= 0 or args.vehicle_mass <= 0 or args.spring_k <= 0 or args.damping_zeta < 0:
        print("Error: --fps, --vehicle-mass, --spring-k must be positive and --damping-zeta >= 0.", file=sys.stderr)
        return 1

    result = evaluate_budget(
        platform=args.platform,
        target_fps=args.fps,
        cpu_particles=args.cpu_particles,
        gpu_particles=args.gpu_particles,
        overdraw_layers=args.overdraw,
        fluid_res=args.fluid_res,
        debris_bodies=args.debris,
        vehicle_mass=args.vehicle_mass,
        spring_stiffness=args.spring_k,
        damping_ratio=args.damping_zeta,
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_report(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
