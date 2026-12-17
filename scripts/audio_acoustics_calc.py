#!/usr/bin/env python3
"""
Audio Acoustics, Doppler, Occlusion & Musical Quantization Calculator
Part of game-experience-engineering-toolkit (agents/audio-immersion-architect.md)

Computes:
1. Early vs Late Reflection timing & wet/dry balance recommendations
2. Doppler Effect frequency shift & semitone offset (c = 343 m/s)
3. Spline/Path vs Direct-Line (1.5x fallback) Occlusion percentage & LPF cutoff
4. Quartz / FMOD / Wwise BPM quantization intervals (Bar, Beat, 8th, 16th)
"""

import argparse
import json
import math
import sys


SPEED_OF_SOUND_MPS = 343.0

MATERIAL_TRANSMISSION = {
    "glass": {"loss": 0.35, "lpf_hz": 3200},
    "wood": {"loss": 0.55, "lpf_hz": 1800},
    "brick": {"loss": 0.78, "lpf_hz": 900},
    "concrete": {"loss": 0.90, "lpf_hz": 550},
    "metal_heavy": {"loss": 0.85, "lpf_hz": 700},
}


def compute_acoustics(
    room_dim_m: float,
    source_speed_mps: float,
    listener_speed_mps: float,
    doppler_scale: float,
    direct_dist_m: float,
    path_dist_m: float,
    max_atten_m: float,
    material: str,
    bpm: float,
    time_sig_num: int,
) -> dict:
    # 1. Early vs Late Reflections (Incidence Studio 50-80 ms boundary + room first-bounce)
    first_reflection_ms = (room_dim_m / SPEED_OF_SOUND_MPS) * 1000.0
    early_window_ms = max(25.0, min(80.0, round(first_reflection_ms * 2.2, 1)))
    if room_dim_m <= 6.0:
        space_type = "small_room_closet"
        rec_early_wet = 0.30
        rec_late_wet = 0.12
    elif room_dim_m <= 20.0:
        space_type = "medium_hall"
        rec_early_wet = 0.25
        rec_late_wet = 0.28
    else:
        space_type = "large_cathedral_hangar"
        rec_early_wet = 0.20
        rec_late_wet = 0.45

    # 2. Doppler Effect: f'/f = (c + v_L * scale) / (c - v_S * scale)
    # Positive speed = moving toward each other
    eff_v_s = max(-SPEED_OF_SOUND_MPS * 0.85, min(SPEED_OF_SOUND_MPS * 0.85, source_speed_mps * doppler_scale))
    eff_v_l = max(-SPEED_OF_SOUND_MPS * 0.85, min(SPEED_OF_SOUND_MPS * 0.85, listener_speed_mps * doppler_scale))
    doppler_ratio = (SPEED_OF_SOUND_MPS + eff_v_l) / (SPEED_OF_SOUND_MPS - eff_v_s)
    doppler_semitones = 12.0 * math.log2(doppler_ratio)

    # 3. Spline/Path vs Direct-Line (1.5x fallback) Occlusion (Rhys Anthony UE5+Wwise model)
    path_ratio = min(1.0, path_dist_m / max_atten_m)
    direct_fallback_ratio = min(1.0, (direct_dist_m / max_atten_m) * 1.5)
    if path_ratio > direct_fallback_ratio:
        chosen_mode = "direct_line_1.5x_fallback"
        base_occ = direct_fallback_ratio
    else:
        chosen_mode = "spline_path"
        base_occ = path_ratio

    mat_info = MATERIAL_TRANSMISSION[material]
    effective_occ = min(1.0, round(base_occ * (0.5 + 0.5 * mat_info["loss"]), 3))
    # Map occlusion [0..1] to LPF cutoff between 20000 Hz (clear) and material LPF (fully occluded)
    est_lpf_hz = round(20000.0 * ((mat_info["lpf_hz"] / 20000.0) ** effective_occ), 1)
    est_volume_attenuation_db = round(-18.0 * effective_occ, 1)

    # 4. Musical Quantization (Quartz / FMOD / Wwise)
    beat_ms = 60000.0 / bpm
    bar_ms = beat_ms * time_sig_num
    eighth_ms = beat_ms / 2.0
    sixteenth_ms = beat_ms / 4.0

    warnings = []
    if doppler_scale > 1.2:
        warnings.append("Doppler Scale > 1.2 can cause harsh pitch whips on fast camera turns or teleports (0.5-1.0 recommended).")
    if early_window_ms > 80.0:
        warnings.append("Early Reflections > 80 ms may be perceived as a distinct slapback echo.")
    if effective_occ >= 0.95:
        warnings.append("Occlusion ~100%: terminate Wwise/FMOD curves at full silence (-inf dB) at 100% for CPU optimization.")

    return {
        "reflections": {
            "room_dim_m": room_dim_m,
            "space_profile": space_type,
            "first_bounce_ms": round(first_reflection_ms, 1),
            "early_reflection_window_ms": early_window_ms,
            "recommended_early_wet": rec_early_wet,
            "recommended_late_wet": rec_late_wet,
        },
        "doppler": {
            "source_speed_mps": source_speed_mps,
            "listener_speed_mps": listener_speed_mps,
            "doppler_scale": doppler_scale,
            "pitch_multiplier": round(doppler_ratio, 4),
            "semitone_shift": round(doppler_semitones, 2),
        },
        "occlusion": {
            "direct_dist_m": direct_dist_m,
            "path_dist_m": path_dist_m,
            "max_attenuation_m": max_atten_m,
            "path_occlusion_raw": round(path_ratio, 3),
            "direct_1_5x_fallback": round(direct_fallback_ratio, 3),
            "selected_mode": chosen_mode,
            "material": material,
            "material_transmission_loss": mat_info["loss"],
            "effective_occlusion_0_to_1": effective_occ,
            "target_lpf_hz": est_lpf_hz,
            "target_volume_db": est_volume_attenuation_db,
            "recommended_update_interval_s": 0.3,
        },
        "quantization": {
            "bpm": bpm,
            "time_signature": f"{time_sig_num}/4",
            "bar_ms": round(bar_ms, 2),
            "beat_quarter_ms": round(beat_ms, 2),
            "eighth_note_ms": round(eighth_ms, 2),
            "sixteenth_note_ms": round(sixteenth_ms, 2),
            "recommended_wwise_crossfade_s": 0.5,
        },
        "warnings": warnings,
    }


def print_report(res: dict) -> None:
    rf = res["reflections"]
    dp = res["doppler"]
    oc = res["occlusion"]
    qt = res["quantization"]

    print("=== AUDIO ACOUSTICS, DOPPLER & QUANTIZATION REPORT ===")
    print("\n[1] Early vs Late Reflections")
    print(
        f"  - Room Dimension: {rf['room_dim_m']} m ({rf['space_profile']}) | First Bounce: {rf['first_bounce_ms']} ms | "
        f"Early Window: {rf['early_reflection_window_ms']} ms"
    )
    print(f"  - Recommended Mix: Early Wet={rf['recommended_early_wet']} | Late Wet={rf['recommended_late_wet']} (avoids mix soup)")
    print("\n[2] Doppler Effect (c = 343 m/s)")
    print(
        f"  - Source={dp['source_speed_mps']} m/s, Listener={dp['listener_speed_mps']} m/s, Scale={dp['doppler_scale']} "
        f"-> Pitch Mult={dp['pitch_multiplier']}x ({dp['semitone_shift']:+.2f} semitones)"
    )
    print("\n[3] Spline/Path vs Direct (1.5x) Occlusion")
    print(
        f"  - Path={oc['path_occlusion_raw']} vs Direct*1.5={oc['direct_1_5x_fallback']} -> Selected: {oc['selected_mode']}"
    )
    print(
        f"  - Material: {oc['material']} (loss={oc['material_transmission_loss']}) -> Effective Occlusion={oc['effective_occlusion_0_to_1']} "
        f"| Target LPF={oc['target_lpf_hz']} Hz | Gain={oc['target_volume_db']} dB (Update: {oc['recommended_update_interval_s']}s)"
    )
    print("\n[4] Quartz / FMOD / Wwise Musical Quantization")
    print(
        f"  - {qt['bpm']} BPM ({qt['time_signature']}) -> Bar={qt['bar_ms']} ms | Quarter={qt['beat_quarter_ms']} ms | "
        f"8th={qt['eighth_note_ms']} ms | 16th={qt['sixteenth_note_ms']} ms"
    )
    if res["warnings"]:
        print("\n[Warnings]")
        for w in res["warnings"]:
            print(f"  ! {w}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audio Acoustics, Doppler, Path Occlusion, and BPM Quantization Calculator"
    )
    parser.add_argument("--room-dim", type=float, default=12.0, help="Characteristic room dimension (meters)")
    parser.add_argument("--source-speed", type=float, default=30.0, help="Source approach speed (m/s, negative = receding)")
    parser.add_argument("--listener-speed", type=float, default=0.0, help="Listener approach speed (m/s)")
    parser.add_argument("--doppler-scale", type=float, default=0.8, help="Doppler scale factor (recommended: 0.5-1.0)")
    parser.add_argument("--direct-dist", type=float, default=8.0, help="Direct distance to source (m)")
    parser.add_argument("--path-dist", type=float, default=18.0, help="Navmesh/spline path distance (m)")
    parser.add_argument("--max-atten", type=float, default=50.0, help="Max Attenuation distance (m)")
    parser.add_argument(
        "--material",
        choices=sorted(MATERIAL_TRANSMISSION.keys()),
        default="concrete",
        help="Obstacle wall material",
    )
    parser.add_argument("--bpm", type=float, default=140.0, help="Music tempo (BPM)")
    parser.add_argument("--time-sig", type=int, default=4, help="Time signature numerator (e.g. 4 -> 4/4)")
    parser.add_argument("--json", action="store_true", help="Output result as JSON")
    args = parser.parse_args()

    if args.room_dim <= 0 or args.max_atten <= 0 or args.bpm <= 0 or args.time_sig <= 0:
        print("Error: --room-dim, --max-atten, --bpm, and --time-sig must be positive.", file=sys.stderr)
        return 1

    res = compute_acoustics(
        room_dim_m=args.room_dim,
        source_speed_mps=args.source_speed,
        listener_speed_mps=args.listener_speed,
        doppler_scale=args.doppler_scale,
        direct_dist_m=args.direct_dist,
        path_dist_m=args.path_dist,
        max_atten_m=args.max_atten,
        material=args.material,
        bpm=args.bpm,
        time_sig_num=args.time_sig,
    )
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print_report(res)
    return 0


if __name__ == "__main__":
    sys.exit(main())
