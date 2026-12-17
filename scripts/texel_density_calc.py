#!/usr/bin/env python3
"""
Texel Density, Trim Sheet & Mipmap Memory Calculator
Companion CLI tool for agents/environment-tech-artist.md.
"""
import argparse
import json
import math

CAMERA_PRESETS = {
    "fps": {"standard": 512, "hero": 1024, "bg": 256, "note": "High close-up crispness (Detail Normals recommended)"},
    "tps": {"standard": 512, "hero": 768, "bg": 256, "note": "Balanced third-person standard"},
    "topdown": {"standard": 256, "hero": 384, "bg": 128, "note": "Overhead / isometric (prioritize macro anti-tiling)"},
    "platformer": {"standard": 256, "hero": 512, "bg": 128, "note": "2.5D / 3D platformer (prioritize silhouette & value hierarchy)"},
    "vr": {"standard": 512, "hero": 1024, "bg": 256, "note": "Stereo crispness balanced against tight VRAM"},
    "racing": {"standard": 256, "hero": 512, "bg": 128, "note": "High-speed traversal + mandatory Anisotropic 16x"},
}

BYTES_PER_PIXEL = {
    "rgba8": 4.0,       # Uncompressed 8-bit RGBA
    "bc7": 1.0,         # BC7 / BC3 / DXT5 (1 byte/px, 8 bpp)
    "bc1": 0.5,         # BC1 / DXT1 (0.5 byte/px, 4 bpp)
    "bc5": 1.0,         # Normal map BC5 (1 byte/px, 8 bpp)
}


def nearest_pow2(val: float) -> int:
    if val <= 16:
        return 16
    return int(2 ** round(math.log2(val)))


def main():
    parser = argparse.ArgumentParser(
        description="Texel density (px/m), recommended texture resolution, and mipmap VRAM calculator."
    )
    parser.add_argument("--camera", choices=list(CAMERA_PRESETS.keys()), default="tps",
                        help="Camera/genre preset")
    parser.add_argument("--world-size-m", type=float, default=4.0,
                        help="Physical size of the modular wall/surface in meters")
    parser.add_argument("--resolution", type=int, default=0,
                        help="Current texture resolution (e.g., 2048). 0 calculates recommended value")
    parser.add_argument("--target-td", type=int, default=0,
                        help="Custom target texel density (px/m). 0 uses camera preset")
    parser.add_argument("--format", dest="tex_format", choices=list(BYTES_PER_PIXEL.keys()), default="bc7",
                        help="VRAM compression format (default: bc7)")
    parser.add_argument("--maps", type=int, default=3,
                        help="Texture maps per material set (e.g., Albedo + Normal + ORM = 3)")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    args = parser.parse_args()

    preset = CAMERA_PRESETS[args.camera]
    target_td = args.target_td if args.target_td > 0 else preset["standard"]
    ideal_res_raw = target_td * args.world_size_m
    recommended_res = nearest_pow2(ideal_res_raw)

    actual_res = args.resolution if args.resolution > 0 else recommended_res
    actual_td = actual_res / args.world_size_m

    bpp = BYTES_PER_PIXEL[args.tex_format]
    base_bytes = actual_res * actual_res * bpp
    with_mips_bytes = base_bytes * (4.0 / 3.0)
    mip_overhead_pct = ((with_mips_bytes - base_bytes) / base_bytes) * 100.0

    total_set_mb = (with_mips_bytes * args.maps) / (1024 * 1024)
    base_mb = base_bytes / (1024 * 1024)
    mips_mb = with_mips_bytes / (1024 * 1024)

    if actual_td > target_td * 1.35:
        status = "OVERSHARP (VRAM waste — drop one tier or use a Trim Sheet)"
    elif actual_td < target_td * 0.7:
        status = "BLURRY (muddy up close — increase resolution or add Detail Normals)"
    else:
        status = "MATCHED (within target range)"

    if args.json:
        print(json.dumps({
            "camera": args.camera,
            "target_td_px_m": target_td,
            "world_size_m": args.world_size_m,
            "recommended_res": recommended_res,
            "actual_res": actual_res,
            "actual_td_px_m": round(actual_td, 1),
            "status": status,
            "format": args.tex_format,
            "maps": args.maps,
            "single_map_no_mips_mb": round(base_mb, 2),
            "single_map_with_mips_mb": round(mips_mb, 2),
            "total_material_set_mb": round(total_set_mb, 2),
        }, indent=2))
        return

    print(f"=== Texel Density & VRAM Report ({args.camera.upper()}) ===")
    print(f"Note                : {preset['note']}")
    print(f"Target Texel Density: {target_td} px/m (Hero: {preset['hero']} px/m, Background: {preset['bg']} px/m)")
    print(f"Surface Size        : {args.world_size_m:.2f} m x {args.world_size_m:.2f} m")
    print(f"Recommended Res     : {recommended_res}x{recommended_res} px (raw: {ideal_res_raw:.0f} px)")
    print(f"Selected Res        : {actual_res}x{actual_res} px -> Actual TD: {actual_td:.1f} px/m")
    print(f"Status              : {status}")

    print("\n--- Modular Trim Sheet Scale Guide ---")
    for m in (4, 2, 1, 0.5):
        print(f"  {m:>3g} m piece -> {nearest_pow2(target_td * m)} px")

    print(f"\n--- Mipmap & VRAM Cost ({args.tex_format.upper()}, {args.maps} maps) ---")
    print(f"  Single map (No Mips)   : {base_mb:.2f} MB")
    print(f"  Single map (With Mips) : {mips_mb:.2f} MB (+{mip_overhead_pct:.1f}% overhead)")
    print(f"  Total material set     : {total_set_mb:.2f} MB")


if __name__ == "__main__":
    main()
