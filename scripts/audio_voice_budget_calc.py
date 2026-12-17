#!/usr/bin/env python3
"""
Audio Voice, DSP CPU, Convolution Reverb & Spatial Raycast Budget Calculator
Part of game-experience-engineering-toolkit (agents/audio-immersion-architect.md)

Evaluates real voice count, codec CPU/RAM mix (PCM/ADPCM vs Vorbis/Opus),
HRTF binaural voices, Convolution Reverb instances, and Wwise Spatial Audio
raycast/diffraction budget against platform targets.
"""

import argparse
import json
import sys


PLATFORM_LIMITS = {
    "mobile": {
        "max_real_voices": 32,
        "max_hrtf_voices": 8,
        "max_conv_reverbs": 0,
        "max_spatial_rays": 8,
        "max_cpu_core_pct": 8.0,
        "max_audio_ram_mb": 48.0,
    },
    "handheld_switch": {
        "max_real_voices": 48,
        "max_hrtf_voices": 16,
        "max_conv_reverbs": 1,
        "max_spatial_rays": 24,
        "max_cpu_core_pct": 10.0,
        "max_audio_ram_mb": 96.0,
    },
    "console_mid_pc": {
        "max_real_voices": 64,
        "max_hrtf_voices": 32,
        "max_conv_reverbs": 2,
        "max_spatial_rays": 35,
        "max_cpu_core_pct": 12.0,
        "max_audio_ram_mb": 192.0,
    },
    "high_end_pc": {
        "max_real_voices": 128,
        "max_hrtf_voices": 64,
        "max_conv_reverbs": 4,
        "max_spatial_rays": 64,
        "max_cpu_core_pct": 15.0,
        "max_audio_ram_mb": 384.0,
    },
}


def evaluate_audio_budget(
    platform: str,
    adpcm_voices: int,
    vorbis_voices: int,
    procedural_voices: int,
    hrtf_voices: int,
    conv_reverb_instances: int,
    spatial_rays: int,
    diffraction_order: int,
    streaming_music_mb: float,
    loaded_sfx_mb: float,
) -> dict:
    lim = PLATFORM_LIMITS[platform]
    total_voices = adpcm_voices + vorbis_voices + procedural_voices

    # Heuristic single-core DSP CPU% estimate
    cpu_adpcm = adpcm_voices * 0.04
    cpu_vorbis = vorbis_voices * 0.14
    cpu_proc = procedural_voices * 0.25
    cpu_hrtf = hrtf_voices * 0.12
    cpu_conv = conv_reverb_instances * 1.80
    cpu_rays = (spatial_rays / 35.0) * (0.45 + 0.22 * diffraction_order)
    total_cpu_pct = round(cpu_adpcm + cpu_vorbis + cpu_proc + cpu_hrtf + cpu_conv + cpu_rays, 2)

    # Streaming files use tiny ring buffer (~2 MB per active stream), loaded SFX sits in RAM
    est_stream_ram_mb = min(12.0, streaming_music_mb * 0.05) if streaming_music_mb > 0 else 0.0
    total_ram_mb = round(loaded_sfx_mb + est_stream_ram_mb, 1)

    issues = []
    actions = []

    if total_voices > lim["max_real_voices"]:
        issues.append(f"Total real voices ({total_voices}) exceed platform cap ({lim['max_real_voices']}).")
        actions.append("Enforce Concurrency / Priority rules to demote distant/low-priority sounds to Virtual Voices; verify On Finished pins on one-shot MetaSounds.")
    if hrtf_voices > lim["max_hrtf_voices"]:
        issues.append(f"HRTF/Binaural voices ({hrtf_voices}) exceed cap ({lim['max_hrtf_voices']}).")
        actions.append("Restrict HRTF to nearby critical 3D emitters (enemies, weapons, dialogue); route distant ambience to standard stereo panning.")
    if conv_reverb_instances > lim["max_conv_reverbs"]:
        issues.append(f"Convolution Reverb instances ({conv_reverb_instances}) exceed cap ({lim['max_conv_reverbs']}).")
        actions.append("Run Convolution Reverb strictly on shared Submix/Aux Buses—never per voice (use algorithmic reverb on Mobile/Switch).")
    if spatial_rays > lim["max_spatial_rays"]:
        issues.append(f"Spatial Audio raycasts ({spatial_rays}/frame) exceed cap ({lim['max_spatial_rays']}).")
        actions.append(f"Set Wwise Primary Rays <= {lim['max_spatial_rays']}, Movement Threshold = 25 cm, Diffraction Order = 1-2, and use simple box acoustic proxies.")
    if diffraction_order > 3:
        issues.append(f"Diffraction Order ({diffraction_order}) introduces unnecessary CPU load.")
        actions.append("Lower Diffraction Order to 1-2 (Wwise 23.1+ preserves direction beyond the limit without hard cutoffs).")
    if total_ram_mb > lim["max_audio_ram_mb"]:
        issues.append(f"Estimated Audio RAM ({total_ram_mb} MB) exceeds platform ceiling ({lim['max_audio_ram_mb']} MB).")
        actions.append("Move long music, dialogue, and ambient beds to Streaming (Vorbis/Opus); enable per-level Bank loading and UE5 Stream Caching.")

    status = "PASS"
    if len(issues) >= 2 or total_cpu_pct > lim["max_cpu_core_pct"] * 1.35:
        status = "VETO_RISK"
    elif issues or total_cpu_pct > lim["max_cpu_core_pct"]:
        status = "WARN"

    return {
        "input": {
            "platform": platform,
            "total_real_voices": total_voices,
            "adpcm_voices": adpcm_voices,
            "vorbis_voices": vorbis_voices,
            "procedural_voices": procedural_voices,
            "hrtf_voices": hrtf_voices,
            "conv_reverb_instances": conv_reverb_instances,
            "spatial_rays_per_frame": spatial_rays,
            "diffraction_order": diffraction_order,
        },
        "estimates": {
            "single_core_cpu_pct": total_cpu_pct,
            "cpu_budget_pct": lim["max_cpu_core_pct"],
            "cpu_breakdown_pct": {
                "adpcm_pcm": round(cpu_adpcm, 2),
                "vorbis_opus": round(cpu_vorbis, 2),
                "procedural_dsp": round(cpu_proc, 2),
                "hrtf_binaural": round(cpu_hrtf, 2),
                "convolution_reverb": round(cpu_conv, 2),
                "spatial_rays_diffraction": round(cpu_rays, 2),
            },
            "estimated_ram_mb": total_ram_mb,
            "ram_budget_mb": lim["max_audio_ram_mb"],
            "recommended_max_emitter_room_aux_sends": 1 if platform == "mobile" else 3,
        },
        "status": status,
        "issues": issues,
        "recommended_actions": actions,
    }


def print_report(res: dict) -> None:
    inp = res["input"]
    est = res["estimates"]
    br = est["cpu_breakdown_pct"]
    print("=== AUDIO VOICE, DSP CPU & RAM BUDGET REPORT ===")
    print(f"Platform: {inp['platform']} | Status: {res['status']}")
    print(
        f"\n[1] Voice & CPU Summary\n"
        f"  - Total Real Voices : {inp['total_real_voices']} (ADPCM={inp['adpcm_voices']}, Vorbis/Opus={inp['vorbis_voices']}, Procedural={inp['procedural_voices']})\n"
        f"  - Single-Core CPU   : {est['single_core_cpu_pct']}% / {est['cpu_budget_pct']}% budget\n"
        f"    (Codec={br['adpcm_pcm']+br['vorbis_opus']:.2f}%, Procedural={br['procedural_dsp']}%, HRTF={br['hrtf_binaural']}%, "
        f"ConvReverb={br['convolution_reverb']}%, SpatialRays={br['spatial_rays_diffraction']}%)\n"
        f"  - Audio RAM         : {est['estimated_ram_mb']} MB / {est['ram_budget_mb']} MB\n"
        f"  - Recommended Aux   : MaxEmitterRoomAuxSends = {est['recommended_max_emitter_room_aux_sends']}"
    )
    if res["issues"]:
        print("\n[Budget Violations Detected]")
        for i in res["issues"]:
            print(f"  ! {i}")
        print("\n[Recommended Actions]")
        for a in res["recommended_actions"]:
            print(f"  -> {a}")
    else:
        print("\n[Result] All voice, DSP, and memory metrics are within target platform budgets.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audio Voice, DSP CPU, Convolution Reverb, and Spatial Raycast Budget Calculator"
    )
    parser.add_argument(
        "--platform",
        choices=sorted(PLATFORM_LIMITS.keys()),
        default="console_mid_pc",
        help="Target platform profile",
    )
    parser.add_argument("--adpcm-voices", type=int, default=32, help="Short SFX (ADPCM/PCM) voice count")
    parser.add_argument("--vorbis-voices", type=int, default=12, help="Compressed (Vorbis/Opus) voice count")
    parser.add_argument("--procedural-voices", type=int, default=4, help="Procedural (MetaSound/DSP) voice count")
    parser.add_argument("--hrtf-voices", type=int, default=16, help="Active HRTF/Binaural voice count")
    parser.add_argument("--conv-reverbs", type=int, default=2, help="Shared Convolution Reverb Bus count")
    parser.add_argument("--spatial-rays", type=int, default=35, help="Wwise/Spatial Audio rays per frame")
    parser.add_argument("--diffraction-order", type=int, default=2, help="Diffraction order (1-4)")
    parser.add_argument("--streaming-mb", type=float, default=250.0, help="Total streamed music/ambience size on disk (MB)")
    parser.add_argument("--loaded-sfx-mb", type=float, default=80.0, help="RAM-resident short SFX bank size (MB)")
    parser.add_argument("--json", action="store_true", help="Output result as JSON")
    args = parser.parse_args()

    res = evaluate_audio_budget(
        platform=args.platform,
        adpcm_voices=args.adpcm_voices,
        vorbis_voices=args.vorbis_voices,
        procedural_voices=args.procedural_voices,
        hrtf_voices=args.hrtf_voices,
        conv_reverb_instances=args.conv_reverbs,
        spatial_rays=args.spatial_rays,
        diffraction_order=args.diffraction_order,
        streaming_music_mb=args.streaming_mb,
        loaded_sfx_mb=args.loaded_sfx_mb,
    )
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print_report(res)
    return 0


if __name__ == "__main__":
    sys.exit(main())
