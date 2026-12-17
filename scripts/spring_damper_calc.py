#!/usr/bin/env python3
"""
spring_damper_calc.py — Active Ragdoll & Secondary Motion Spring-Damper Calculator
game-experience-engineering-toolkit / character-animation-lead

Calculates stiffness (k), damping (c), damping ratio (zeta), and physics tick
stability for Hooke's Law (F = k * x - c * v) Active Ragdolls (Godot
Generic6DOFJoint3D, Unity ConfigurableJoint, UE5 Physics Control) and
secondary motion chains (hair, capes, accessories, organic tissue).
"""

import argparse
import json
import math
import sys


PRESETS = {
    "active_ragdoll": {
        "label": "Active Ragdoll (Torso / Limb Tracking)",
        "mass": 12.0,
        "frequency_hz": 3.5,
        "zeta": 0.90,
        "note": "Keep pelvis kinematic; limbs track animation firmly without jitter.",
    },
    "fleshy": {
        "label": "Organic / Fleshy Secondary Motion (Ragdoll Dynamics)",
        "mass": 2.0,
        "frequency_hz": 2.8,
        "zeta": 0.85,
        "note": "High damping (zeta ~0.85-1.0) prevents robotic ringing and imparts natural weight.",
    },
    "hair_chain": {
        "label": "Ponytail / Scarf Bone Chain",
        "mass": 0.4,
        "frequency_hz": 2.2,
        "zeta": 0.65,
        "note": "Slightly underdamped oscillation responds naturally to wind and running cadence.",
    },
    "cape": {
        "label": "Cape / Long Skirt (Spring Bone)",
        "mass": 1.2,
        "frequency_hz": 1.8,
        "zeta": 0.75,
        "note": "Heavy cloth feel; add angular limits to prevent over-stretching at sprint speed.",
    },
    "stiff_armor": {
        "label": "Armor Plate / Holster / Accessory",
        "mass": 1.5,
        "frequency_hz": 5.0,
        "zeta": 1.00,
        "note": "Critically damped (zeta = 1.0): zero bounce-back, subtle micro-response on impact.",
    },
}


def compute_spring_damper(mass: float, frequency_hz: float, zeta: float, tick_rate: int) -> dict:
    omega_n = 2.0 * math.pi * frequency_hz  # Natural angular frequency (rad/s)
    stiffness_k = mass * (omega_n ** 2)
    critical_damping = 2.0 * mass * omega_n
    damping_c = zeta * critical_damping

    dt = 1.0 / tick_rate
    # Semi-implicit Euler integrator stability ratio (omega_n * dt < 0.5 ideal, > 1.0 unstable)
    stability_ratio = omega_n * dt
    if stability_ratio <= 0.35:
        stability = "STABLE (Safe)"
    elif stability_ratio <= 0.70:
        stability = "MARGINAL (Sub-stepping or higher physics tick recommended)"
    else:
        stability = "UNSTABLE (Explosion/Jitter Risk! Lower frequency or raise tick rate)"

    # Approximate 2% settling time
    if zeta > 0:
        settling_time_s = 4.0 / (zeta * omega_n)
    else:
        settling_time_s = float("inf")

    if zeta < 0.95:
        regime = "Underdamped (Mild oscillation)"
    elif zeta <= 1.05:
        regime = "Critically Damped (Fastest, zero overshoot)"
    else:
        regime = "Overdamped (Heavy/viscous, slow return)"

    return {
        "inputs": {
            "mass_kg": round(mass, 3),
            "frequency_hz": round(frequency_hz, 3),
            "damping_ratio_zeta": round(zeta, 3),
            "physics_tick_hz": tick_rate,
        },
        "hooke_parameters": {
            "natural_freq_rad_s": round(omega_n, 3),
            "stiffness_k": round(stiffness_k, 2),
            "damping_c": round(damping_c, 2),
            "critical_damping_c_crit": round(critical_damping, 2),
        },
        "behavior": {
            "regime": regime,
            "settling_time_s": round(settling_time_s, 3) if math.isfinite(settling_time_s) else None,
            "stability_ratio_omega_dt": round(stability_ratio, 3),
            "stability_status": stability,
        },
        "engine_hints": {
            "godot_gdscript": f"var force = {stiffness_k:.2f} * displacement - {damping_c:.2f} * velocity",
            "unity_joint": f"positionSpring = {stiffness_k:.1f}f, positionDamper = {damping_c:.1f}f",
            "ue5_physics_control": f"Angular/Linear Strength ~ {max(1.0, frequency_hz * 2.5):.1f}, Damping Ratio = {zeta:.2f}",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Hooke's Law spring-damper calculator for Active Ragdolls and secondary motion."
    )
    parser.add_argument(
        "--preset",
        choices=list(PRESETS.keys()),
        help="Select preset profile (auto-populates mass/frequency/zeta)",
    )
    parser.add_argument("--mass", type=float, help="Mass (kg)")
    parser.add_argument("--frequency", type=float, help="Natural frequency (Hz)")
    parser.add_argument("--zeta", type=float, help="Damping ratio (0.6=oscillatory, 1.0=critical)")
    parser.add_argument("--tick-rate", type=int, default=60, help="Physics tick rate (Hz, default: 60)")
    parser.add_argument("--json", action="store_true", help="Output result as JSON")

    args = parser.parse_args()

    preset_info = PRESETS[args.preset] if args.preset else None
    mass = args.mass if args.mass is not None else (preset_info["mass"] if preset_info else 2.0)
    freq = args.frequency if args.frequency is not None else (preset_info["frequency_hz"] if preset_info else 3.0)
    zeta = args.zeta if args.zeta is not None else (preset_info["zeta"] if preset_info else 0.85)

    if mass <= 0 or freq <= 0 or zeta < 0 or args.tick_rate <= 0:
        print("ERROR: mass, frequency, and tick-rate must be > 0, and zeta >= 0.", file=sys.stderr)
        return 1

    res = compute_spring_damper(mass, freq, zeta, args.tick_rate)
    if preset_info:
        res["preset"] = preset_info["label"]
        res["note"] = preset_info["note"]

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    hp = res["hooke_parameters"]
    bh = res["behavior"]
    eh = res["engine_hints"]
    print("=== Spring-Damper Calibration Report ===")
    if preset_info:
        print(f"Preset          : {preset_info['label']}")
        print(f"Note            : {preset_info['note']}")
    print(f"Inputs          : Mass={mass} kg | Frequency={freq} Hz | Zeta={zeta} | Tick={args.tick_rate} Hz")
    print("\n--- Hooke's Law Parameters ---")
    print(f"  Stiffness (k) : {hp['stiffness_k']} N/m")
    print(f"  Damping (c)   : {hp['damping_c']} N*s/m (Critical c: {hp['critical_damping_c_crit']})")
    print(f"  Regime        : {bh['regime']}")
    print(f"  Settling (~2%): {bh['settling_time_s']} s")
    print(f"  Stability     : omega*dt = {bh['stability_ratio_omega_dt']} -> {bh['stability_status']}")
    print("\n--- Engine Implementation Hints ---")
    print(f"  Godot 4       : {eh['godot_gdscript']}")
    print(f"  Unity         : {eh['unity_joint']}")
    print(f"  UE5           : {eh['ue5_physics_control']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
