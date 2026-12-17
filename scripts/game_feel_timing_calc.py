#!/usr/bin/env python3
"""
Game Feel Timing, Jump Math & Trauma^2 Screen Shake Calculator
Part of game-experience-engineering-toolkit (agents/gameplay-feel-vfx.md)

Computes frame-rate-independent camera smoothing coefficients, Hit Stop
frame counts, Coyote Time / Input Buffer windows, Trauma^2 shake decay,
and platformer jump physics (initial velocity, rise/fall gravity, jump cut).
"""

import argparse
import json
import math
import sys


GENRE_PRESETS = {
    "platformer": {
        "hitstop_light_ms": 35.0,
        "hitstop_heavy_ms": 75.0,
        "coyote_ms": 115.0,
        "input_buffer_ms": 125.0,
        "fall_gravity_mult": 2.0,
        "jump_cut_mult": 0.5,
        "apex_gravity_mult": 0.5,
        "cam_smooth_speed": 10.0,
        "lookahead_ratio": 0.22,
        "trauma_decay_per_s": 0.65,
        "juice_dial": 0.80,
    },
    "action_tps": {
        "hitstop_light_ms": 50.0,
        "hitstop_heavy_ms": 130.0,
        "coyote_ms": 95.0,
        "input_buffer_ms": 160.0,
        "fall_gravity_mult": 1.6,
        "jump_cut_mult": 0.6,
        "apex_gravity_mult": 0.7,
        "cam_smooth_speed": 11.0,
        "lookahead_ratio": 0.12,
        "trauma_decay_per_s": 0.55,
        "juice_dial": 0.80,
    },
    "fighting": {
        "hitstop_light_ms": 120.0,
        "hitstop_heavy_ms": 240.0,
        "coyote_ms": 0.0,
        "input_buffer_ms": 133.0,
        "fall_gravity_mult": 1.8,
        "jump_cut_mult": 1.0,
        "apex_gravity_mult": 0.85,
        "cam_smooth_speed": 12.0,
        "lookahead_ratio": 0.0,
        "trauma_decay_per_s": 0.80,
        "juice_dial": 0.85,
    },
    "fps": {
        "hitstop_light_ms": 0.0,
        "hitstop_heavy_ms": 20.0,
        "coyote_ms": 75.0,
        "input_buffer_ms": 80.0,
        "fall_gravity_mult": 1.35,
        "jump_cut_mult": 0.8,
        "apex_gravity_mult": 0.9,
        "cam_smooth_speed": 0.0,
        "lookahead_ratio": 0.0,
        "trauma_decay_per_s": 0.90,
        "juice_dial": 0.70,
    },
    "topdown": {
        "hitstop_light_ms": 40.0,
        "hitstop_heavy_ms": 90.0,
        "coyote_ms": 0.0,
        "input_buffer_ms": 140.0,
        "fall_gravity_mult": 1.5,
        "jump_cut_mult": 1.0,
        "apex_gravity_mult": 1.0,
        "cam_smooth_speed": 9.0,
        "lookahead_ratio": 0.20,
        "trauma_decay_per_s": 0.60,
        "juice_dial": 0.80,
    },
    "vr": {
        "hitstop_light_ms": 0.0,
        "hitstop_heavy_ms": 0.0,
        "coyote_ms": 80.0,
        "input_buffer_ms": 90.0,
        "fall_gravity_mult": 1.2,
        "jump_cut_mult": 1.0,
        "apex_gravity_mult": 1.0,
        "cam_smooth_speed": 0.0,
        "lookahead_ratio": 0.0,
        "trauma_decay_per_s": 1.0,
        "juice_dial": 0.50,
    },
}


def compute_game_feel(
    genre: str,
    target_fps: int,
    jump_height: float,
    time_to_apex: float,
    trauma_add: float,
    multiplayer: bool,
) -> dict:
    p = GENRE_PRESETS[genre]
    dt = 1.0 / target_fps

    # Adjust Hit Stop for multiplayer (prevent global freeze / shorten FFA)
    mp_scale = 0.65 if multiplayer else 1.0
    hs_light_ms = round(p["hitstop_light_ms"] * mp_scale, 1)
    hs_heavy_ms = round(p["hitstop_heavy_ms"] * mp_scale, 1)

    # Kinematic jump math: h = 0.5 * g * t^2 -> g = 2*h / t^2, v0 = g * t
    rise_gravity = (2.0 * jump_height) / (time_to_apex ** 2)
    jump_velocity = rise_gravity * time_to_apex
    fall_gravity = rise_gravity * p["fall_gravity_mult"]
    apex_gravity = rise_gravity * p["apex_gravity_mult"]
    time_to_fall = math.sqrt((2.0 * jump_height) / fall_gravity)
    total_air_time = time_to_apex + time_to_fall

    # Frame-rate independent exponential smoothing factor: 1 - exp(-speed * dt)
    if p["cam_smooth_speed"] > 0:
        alpha_target = 1.0 - math.exp(-p["cam_smooth_speed"] * dt)
        alpha_30 = 1.0 - math.exp(-p["cam_smooth_speed"] * (1.0 / 30.0))
        alpha_120 = 1.0 - math.exp(-p["cam_smooth_speed"] * (1.0 / 120.0))
        settle_95_s = -math.log(0.05) / p["cam_smooth_speed"]
    else:
        alpha_target = alpha_30 = alpha_120 = settle_95_s = 0.0

    # Trauma^2 shake metrics
    clamped_trauma = max(0.0, min(1.0, trauma_add))
    if genre == "vr":
        shake_peak = 0.0
        shake_duration_s = 0.0
    else:
        shake_peak = (clamped_trauma ** 2) * p["juice_dial"]
        shake_duration_s = clamped_trauma / p["trauma_decay_per_s"]

    warnings = []
    if genre == "vr":
        warnings.append(
            "VR mode: Keep Screen Shake, Camera Lag, and global Hit Stop disabled; deliver feedback via Haptics + local VFX/Audio."
        )
    if multiplayer:
        warnings.append(
            "Multiplayer active: Never freeze global Time.timeScale; freeze only attacker/defender animators (CustomTimeDilation / Animator.speed=0)."
        )
    if genre == "fps" and p["cam_smooth_speed"] == 0.0:
        warnings.append(
            "FPS mode: Camera Lag is disabled on camera look (1:1 instant aim response is mandatory)."
        )

    return {
        "input": {
            "genre": genre,
            "target_fps": target_fps,
            "frame_ms": round(dt * 1000.0, 2),
            "multiplayer": multiplayer,
            "jump_height_units": jump_height,
            "time_to_apex_s": time_to_apex,
            "trauma_add": clamped_trauma,
        },
        "hit_stop": {
            "light_ms": hs_light_ms,
            "light_frames": round(hs_light_ms / (dt * 1000.0), 1),
            "heavy_ms": hs_heavy_ms,
            "heavy_frames": round(hs_heavy_ms / (dt * 1000.0), 1),
            "mode": "local_actor_only" if (multiplayer or genre == "vr") else "global_or_local",
        },
        "forgiveness": {
            "coyote_ms": p["coyote_ms"],
            "coyote_frames": round(p["coyote_ms"] / (dt * 1000.0), 1),
            "input_buffer_ms": p["input_buffer_ms"],
            "input_buffer_frames": round(p["input_buffer_ms"] / (dt * 1000.0), 1),
        },
        "jump_math": {
            "jump_velocity_v0": round(jump_velocity, 3),
            "rise_gravity": round(rise_gravity, 3),
            "fall_gravity": round(fall_gravity, 3),
            "fall_gravity_mult": p["fall_gravity_mult"],
            "apex_gravity": round(apex_gravity, 3),
            "jump_cut_velocity_mult": p["jump_cut_mult"],
            "time_to_fall_s": round(time_to_fall, 3),
            "total_air_time_s": round(total_air_time, 3),
        },
        "camera_smoothing": {
            "exp_speed": p["cam_smooth_speed"],
            "alpha_at_target_fps": round(alpha_target, 4),
            "alpha_at_30fps": round(alpha_30, 4),
            "alpha_at_120fps": round(alpha_120, 4),
            "time_to_95pct_s": round(settle_95_s, 3),
            "lookahead_screen_ratio": p["lookahead_ratio"],
        },
        "trauma_shake": {
            "juice_dial_default": p["juice_dial"],
            "decay_per_s": p["trauma_decay_per_s"],
            "peak_shake_trauma_sq": round(shake_peak, 4),
            "duration_to_zero_s": round(shake_duration_s, 3),
            "hud_shake": False,
            "accessibility_off_toggle_required": True,
        },
        "warnings": warnings,
    }


def print_report(res: dict) -> None:
    inp = res["input"]
    hs = res["hit_stop"]
    fg = res["forgiveness"]
    jm = res["jump_math"]
    cm = res["camera_smoothing"]
    ts = res["trauma_shake"]

    print("=== GAME FEEL TIMING & JUMP MATH REPORT ===")
    print(
        f"Genre: {inp['genre']} | Target FPS: {inp['target_fps']} ({inp['frame_ms']} ms/frame) | Multiplayer: {inp['multiplayer']}"
    )
    print("\n[1] Hit Stop (Impact Freeze)")
    print(f"  - Light Hit   : {hs['light_ms']} ms ({hs['light_frames']} frames) | Mode: {hs['mode']}")
    print(f"  - Heavy Hit   : {hs['heavy_ms']} ms ({hs['heavy_frames']} frames)")
    print("\n[2] Player Forgiveness")
    print(f"  - Coyote Time : {fg['coyote_ms']} ms ({fg['coyote_frames']} frames)")
    print(f"  - Input Buffer: {fg['input_buffer_ms']} ms ({fg['input_buffer_frames']} frames)")
    print(f"\n[3] Jump Math (h={inp['jump_height_units']}, t_apex={inp['time_to_apex_s']}s)")
    print(f"  - Initial Vel (v0)   : {jm['jump_velocity_v0']} units/s")
    print(f"  - Rise Gravity       : {jm['rise_gravity']} units/s^2")
    print(f"  - Fall Gravity       : {jm['fall_gravity']} units/s^2 ({jm['fall_gravity_mult']}x)")
    print(f"  - Apex Gravity       : {jm['apex_gravity']} units/s^2")
    print(f"  - Jump Cut Mult      : {jm['jump_cut_velocity_mult']}x | Total Air Time: {jm['total_air_time_s']}s")
    print("\n[4] Frame-Rate Independent Camera (1 - exp(-speed * dt))")
    print(
        f"  - Speed: {cm['exp_speed']} | Alpha@{inp['target_fps']}fps={cm['alpha_at_target_fps']} "
        f"(30fps={cm['alpha_at_30fps']}, 120fps={cm['alpha_at_120fps']}) | 95% Settle: {cm['time_to_95pct_s']}s"
    )
    print(f"  - Look-Ahead Ratio   : {cm['lookahead_screen_ratio']}x screen width (~0.5s hysteresis)")
    print("\n[5] Trauma^2 Screen Shake")
    print(
        f"  - Trauma={inp['trauma_add']} | Juice Dial={ts['juice_dial_default']} | "
        f"Peak Intensity (trauma^2*dial)={ts['peak_shake_trauma_sq']} | Decay Time={ts['duration_to_zero_s']}s"
    )
    print("  - HUD Shake: OFF (Mandatory) | Shake Off Toggle: MANDATORY")
    if res["warnings"]:
        print("\n[Warnings]")
        for w in res["warnings"]:
            print(f"  ! {w}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Game Feel Timing, Jump Math, and Trauma^2 Screen Shake Calculator"
    )
    parser.add_argument(
        "--genre",
        choices=sorted(GENRE_PRESETS.keys()),
        default="platformer",
        help="Game genre preset (default: platformer)",
    )
    parser.add_argument("--fps", type=int, default=60, help="Target frame rate (default: 60)")
    parser.add_argument("--jump-height", type=float, default=3.5, help="Jump height (meters/units)")
    parser.add_argument("--time-to-apex", type=float, default=0.38, help="Time to reach jump apex (s)")
    parser.add_argument("--trauma", type=float, default=0.45, help="Trauma added per hit [0..1]")
    parser.add_argument("--multiplayer", action="store_true", help="Enable Online/Co-op multiplayer mode")
    parser.add_argument("--json", action="store_true", help="Output result as JSON")
    args = parser.parse_args()

    if args.fps <= 0 or args.jump_height <= 0 or args.time_to_apex <= 0:
        print("Error: --fps, --jump-height, and --time-to-apex must be positive.", file=sys.stderr)
        return 1

    result = compute_game_feel(
        genre=args.genre,
        target_fps=args.fps,
        jump_height=args.jump_height,
        time_to_apex=args.time_to_apex,
        trauma_add=args.trauma,
        multiplayer=args.multiplayer,
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_report(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
