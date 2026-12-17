#!/usr/bin/env python3
"""
UE5 Landscape Sizing & World Partition Streaming Calculator
Companion CLI tool for agents/environment-tech-artist.md.
"""
import argparse
import json

# Official UE5 recommended Landscape sizes (1 quad = 1 meter at default XY scale 100)
RECOMMENDED_CONFIGS = [
    {"km": 0.5, "quads": 63,  "sections": 2, "components": 4},   # 505 x 505
    {"km": 1.0, "quads": 63,  "sections": 2, "components": 8},   # 1009 x 1009
    {"km": 2.0, "quads": 63,  "sections": 2, "components": 16},  # 2017 x 2017
    {"km": 4.0, "quads": 63,  "sections": 2, "components": 32},  # 4033 x 4033
    {"km": 8.0, "quads": 127, "sections": 2, "components": 32},  # 8129 x 8129
]


def select_config(target_km: float):
    return min(RECOMMENDED_CONFIGS, key=lambda c: abs(c["km"] - target_km))


def main():
    parser = argparse.ArgumentParser(
        description="UE5 Landscape (quads/sections/components) and World Partition streaming calculator."
    )
    parser.add_argument("--target-km", type=float, default=4.0,
                        help="Target map edge length in km (e.g., 1, 2, 4, 8)")
    parser.add_argument("--grid-size", type=int, default=2,
                        help="Components per World Partition streaming proxy (default: 2)")
    parser.add_argument("--cell-size-m", type=int, default=256,
                        help="World Partition Spatial Hash Cell Size in meters (default: 256)")
    parser.add_argument("--loading-range-m", type=int, default=512,
                        help="World Partition Loading Range in meters (default: 512)")
    parser.add_argument("--scale-m", type=float, default=1.0,
                        help="Landscape XY scale (default: 1.0 m/quad = UE5 scale 100)")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    args = parser.parse_args()

    cfg = select_config(args.target_km)
    quads = cfg["quads"]
    sections = cfg["sections"]
    comps_per_side = cfg["components"]
    total_comps = comps_per_side * comps_per_side

    res_per_side = quads * sections * comps_per_side + 1
    size_m = (res_per_side - 1) * args.scale_m
    area_km2 = (size_m / 1000.0) ** 2

    heightmap_mb = (res_per_side * res_per_side * 2) / (1024 * 1024)
    proxies_per_side = max(1, comps_per_side // args.grid_size)
    total_proxies = proxies_per_side * proxies_per_side

    active_radius_cells = max(1, int(round(args.loading_range_m / args.cell_size_m)))
    active_cells_approx = (2 * active_radius_cells + 1) ** 2

    if args.json:
        print(json.dumps({
            "target_km": args.target_km,
            "quads": quads,
            "sections_per_component": sections,
            "components_per_side": comps_per_side,
            "total_components": total_comps,
            "overall_resolution": res_per_side,
            "world_size_m": round(size_m, 1),
            "area_km2": round(area_km2, 2),
            "raw_heightmap_16bit_mb": round(heightmap_mb, 2),
            "partition_grid_size": args.grid_size,
            "total_streaming_proxies": total_proxies,
            "cell_size_m": args.cell_size_m,
            "loading_range_m": args.loading_range_m,
            "estimated_active_cells": active_cells_approx,
        }, indent=2))
        return

    print("=== UE5 Landscape & World Partition Sizing Report ===")
    print(f"Target Size            : {args.target_km:.2f} km x {args.target_km:.2f} km")
    print(f"Recommended Layout     : {quads}x{quads} quads | {sections}x{sections} sections/comp | {comps_per_side}x{comps_per_side} components")
    print(f"Total Components       : {total_comps}")
    print(f"Overall Resolution     : {res_per_side} x {res_per_side} vertices")
    print(f"Actual World Size      : {size_m:.0f} m x {size_m:.0f} m ({area_km2:.2f} km^2)")
    print(f"Raw Heightmap (16-bit) : {heightmap_mb:.2f} MB (excluding weightmap layers)")

    print("\n--- World Partition Streaming Plan ---")
    print(f"Partition Grid Size    : {args.grid_size} components/proxy -> {proxies_per_side}x{proxies_per_side} = {total_proxies} LandscapeStreamingProxies")
    print(f"Spatial Hash Cell Size : {args.cell_size_m} m")
    print(f"Loading Range          : {args.loading_range_m} m")
    print(f"Est. Active Cells      : ~{active_cells_approx} cells ({(2*active_radius_cells+1)}x{(2*active_radius_cells+1)} grid window)")
    print("\nNote: Enable One File Per Actor (OFPA) for team collaboration and")
    print("      Data Layers (Unloaded -> Loaded -> Activated) for hitch-free state transitions.")


if __name__ == "__main__":
    main()
