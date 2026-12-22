#!/usr/bin/env python3
"""WorldForge Level 1 farming plot generator. Blender-free, deterministic, Y-up."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import trimesh

FOOTPRINT = 2.4
GENERATOR_VERSION = "0.3.0"


def chamfered_box(extents: tuple[float, float, float], bevel: float) -> trimesh.Trimesh:
    """Create a softly bevelled timber/soil component using a convex hull."""
    hx, hy, hz = (v / 2.0 for v in extents)
    b = min(bevel, hx * 0.4, hy * 0.4, hz * 0.4)
    points = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                points.append((sx * (hx - b), sy * (hy - b), sz * (hz - b)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            points.extend(((sx * hx, sy * (hy - b), 0), (sx * (hx - b), sy * hy, 0)))
    for sx in (-1, 1):
        for sz in (-1, 1):
            points.extend(((sx * hx, 0, sz * (hz - b)), (sx * (hx - b), 0, sz * hz)))
    for sy in (-1, 1):
        for sz in (-1, 1):
            points.extend(((0, sy * hy, sz * (hz - b)), (0, sy * (hy - b), sz * hz)))
    return trimesh.convex.convex_hull(np.asarray(points, dtype=np.float64))


def paint(mesh: trimesh.Trimesh, color: tuple[int, int, int],
          rng: np.random.Generator, variation: float = 0.025) -> None:
    factor = rng.uniform(1.0 - variation, 1.0 + variation, len(mesh.faces))
    rgba = np.empty((len(mesh.faces), 4), dtype=np.uint8)
    for channel, value in enumerate(color):
        rgba[:, channel] = np.clip(value * factor, 0, 255).astype(np.uint8)
    rgba[:, 3] = 255
    mesh.visual.face_colors = rgba


def add_mesh(scene: trimesh.Scene, name: str, mesh: trimesh.Trimesh) -> None:
    scene.add_geometry(mesh, node_name=name, geom_name=name)


def add_component(scene: trimesh.Scene, name: str,
                  center: tuple[float, float, float],
                  size: tuple[float, float, float],
                  color: tuple[int, int, int],
                  rng: np.random.Generator, bevel: float | None = None) -> None:
    mesh = chamfered_box(size, bevel if bevel is not None else min(size) * 0.12)
    mesh.apply_translation(center)
    paint(mesh, color, rng, 0.025)
    add_mesh(scene, name, mesh)


def soil_height(x: float, z: float) -> float:
    """Three broad planting crowns with two shallow, continuous furrows."""
    crowns = sum(0.031 * np.exp(-((x - c) / 0.255) ** 2) for c in (-0.68, 0.0, 0.68))
    furrows = 0.018 * (
        np.exp(-((x + 0.34) / 0.105) ** 2)
        + np.exp(-((x - 0.34) / 0.105) ** 2)
    )
    gentle_lengthwise = 0.0025 * np.cos(z * 2.1)
    return 0.274 + crowns - furrows + gentle_lengthwise


def make_soil_surface(resolution: int = 88) -> trimesh.Trimesh:
    xs = np.linspace(-1.035, 1.035, resolution)
    zs = np.linspace(-1.035, 1.035, resolution)
    vertices, colors, faces = [], [], []
    for z in zs:
        for x in xs:
            y = soil_height(float(x), float(z))
            vertices.append((x, y, z))
            furrow = max(
                np.exp(-((x + 0.34) / 0.15) ** 2),
                np.exp(-((x - 0.34) / 0.15) ** 2),
            )
            crown = max(np.exp(-((x - c) / 0.29) ** 2) for c in (-0.68, 0.0, 0.68))
            tone = 1.0 - 0.075 * furrow + 0.025 * crown + 0.008 * np.cos(z * 2.1)
            colors.append((
                int(np.clip(105 * tone, 0, 255)),
                int(np.clip(63 * tone, 0, 255)),
                int(np.clip(36 * tone, 0, 255)),
                255,
            ))
    for iz in range(resolution - 1):
        for ix in range(resolution - 1):
            a = iz * resolution + ix
            b, c, d = a + 1, a + resolution, a + resolution + 1
            faces.extend(((a, c, b), (b, c, d)))
    mesh = trimesh.Trimesh(vertices=np.asarray(vertices), faces=np.asarray(faces), process=False)
    mesh.visual.vertex_colors = np.asarray(colors, dtype=np.uint8)
    mesh.fix_normals()
    return mesh


def build_plot(seed: int = 7) -> trimesh.Scene:
    rng = np.random.default_rng(seed)
    scene = trimesh.Scene()

    # Soil volume is inset beneath the sculpted, visibly plantable surface.
    soil_body = chamfered_box((2.055, 0.205, 2.055), 0.025)
    soil_body.apply_translation((0.0, 0.1575, 0.0))
    paint(soil_body, (76, 45, 27), rng, 0.018)
    add_mesh(scene, "soil_volume", soil_body)
    add_mesh(scene, "cultivated_soil_ridges_and_furrows", make_soil_surface())

    # Four substantial rails; end grain and overlap imply a built retaining frame.
    wood_top = (119, 76, 46)
    wood_front = (103, 63, 38)
    wood_side = (91, 55, 34)
    rail_y = 0.185
    rail_h = 0.285
    rail_z = 1.105
    rail_x = 1.105
    add_component(scene, "front_retaining_beam", (0, rail_y, -rail_z),
                  (2.30, rail_h, 0.19), wood_front, rng, 0.035)
    add_component(scene, "back_retaining_beam", (0, rail_y, rail_z),
                  (2.30, rail_h, 0.19), wood_front, rng, 0.035)
    add_component(scene, "left_retaining_beam", (-rail_x, rail_y, 0),
                  (0.19, rail_h, 2.11), wood_side, rng, 0.032)
    add_component(scene, "right_retaining_beam", (rail_x, rail_y, 0),
                  (0.19, rail_h, 2.11), wood_side, rng, 0.032)

    # Corner posts are structural joinery, kept flush within the 2.4-unit footprint.
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 1.055, sz * 1.055
            add_component(scene, f"corner_post_{sx}_{sz}", (x, 0.205, z),
                          (0.205, 0.36, 0.205), (132, 86, 52), rng, 0.025)
            # Small recessed-looking wooden pegs: subtle construction detail, not decoration.
            peg = trimesh.creation.cylinder(radius=0.025, height=0.009, sections=12)
            peg.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, (1, 0, 0)))
            peg.apply_translation((x, 0.205, z - sz * 0.104))
            paint(peg, (65, 43, 29), rng, 0.01)
            add_mesh(scene, f"joinery_peg_{sx}_{sz}", peg)

    # Restrained lengthwise grain relief on the outward-facing long beam faces.
    grain = (75, 45, 29)
    for side, z in (("front", -1.202), ("back", 1.202)):
        for i, x in enumerate((-0.62, -0.05, 0.53)):
            length = (0.30, 0.42, 0.27)[i]
            add_component(scene, f"grain_relief_{side}_{i}",
                          (x, 0.205 + (i - 1) * 0.045, z),
                          (length, 0.006, 0.003), grain, rng, 0.001)

    scene.metadata.update({
        "asset_id": "farming_plot_level_01",
        "generator": "WorldForge Asset Factory",
        "generator_version": GENERATOR_VERSION,
        "level": 1,
        "seed": int(seed),
        "coordinate_system": "Y-up",
        "origin": "center of ground-contact footprint",
        "footprint": [FOOTPRINT, FOOTPRINT],
        "units": "world units",
        "visual_status": "pending_user_acceptance",
        "art_direction": "mature_semi_realistic_restrained_fantasy",
        "contains_crop_or_environmental_dressing": False,
    })
    return scene


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate WorldForge farming plot Level 1.")
    parser.add_argument("--output", type=Path,
                        default=Path("artifacts/farming_plot_level_01_v03.glb"))
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    scene = build_plot(seed=args.seed)
    args.output.write_bytes(scene.export(file_type="glb"))
    sidecar = {
        "asset_id": "farming_plot_level_01",
        "generator_version": GENERATOR_VERSION,
        "level": 1,
        "seed": args.seed,
        "format": "glb",
        "coordinate_system": "Y-up",
        "origin": "center of ground-contact footprint",
        "footprint": [FOOTPRINT, FOOTPRINT],
        "status": "pending_visual_acceptance",
        "art_direction": "mature_semi_realistic_restrained_fantasy",
        "crop_and_environmental_dressing_included": False,
    }
    args.output.with_suffix(".json").write_text(json.dumps(sidecar, indent=2), encoding="utf-8")
    bounds = scene.bounds
    dimensions = bounds[1] - bounds[0]
    triangles = sum(len(g.faces) for g in scene.geometry.values())
    print(f"Exported: {args.output}")
    print(f"Geometries: {len(scene.geometry)} | Triangles: {triangles}")
    print(f"Bounds: {dimensions.round(4).tolist()} | Seed: {args.seed}")


if __name__ == "__main__":
    main()
