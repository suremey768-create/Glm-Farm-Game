#!/usr/bin/env python3
"""WorldForge Level 1 farming plot generator. Blender-free, deterministic, Y-up."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import trimesh

FOOTPRINT = 2.4
GENERATOR_VERSION = "0.2.0"


def chamfered_box(extents: tuple[float, float, float], bevel: float) -> trimesh.Trimesh:
    """Create a compact bevelled beam using a convex hull."""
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


def paint(mesh: trimesh.Trimesh, color: tuple[int, int, int], rng: np.random.Generator,
          variation: float = 0.035) -> None:
    """Apply restrained per-face color variation, avoiding noisy speckling."""
    factor = rng.uniform(1.0 - variation, 1.0 + variation, len(mesh.faces))
    rgba = np.empty((len(mesh.faces), 4), dtype=np.uint8)
    for channel, value in enumerate(color):
        rgba[:, channel] = np.clip(value * factor, 0, 255).astype(np.uint8)
    rgba[:, 3] = 255
    mesh.visual.face_colors = rgba


def add_mesh(scene: trimesh.Scene, name: str, mesh: trimesh.Trimesh) -> None:
    scene.add_geometry(mesh, node_name=name, geom_name=name)


def add_beam(scene: trimesh.Scene, name: str, center: tuple[float, float, float],
             size: tuple[float, float, float], color: tuple[int, int, int],
             rng: np.random.Generator) -> None:
    beam = chamfered_box(size, min(size) * 0.13)
    beam.apply_translation(center)
    paint(beam, color, rng, 0.045)
    add_mesh(scene, name, beam)


def soil_height(x: float, z: float) -> float:
    # Three broad cultivation crowns and two shallow irrigation channels.
    ridges = sum(0.052 * np.exp(-((x - c) / 0.235) ** 2) for c in (-0.68, 0.0, 0.68))
    channels = 0.027 * (
        np.exp(-((x + 0.34) / 0.085) ** 2)
        + np.exp(-((x - 0.34) / 0.085) ** 2)
    )
    gentle_crossfall = 0.0035 * np.cos(z * 2.8)
    return 0.292 + ridges - channels + gentle_crossfall


def make_soil_surface(resolution: int = 72) -> trimesh.Trimesh:
    xs = np.linspace(-1.035, 1.035, resolution)
    zs = np.linspace(-1.035, 1.035, resolution)
    vertices, colors, faces = [], [], []
    for z in zs:
        for x in xs:
            y = soil_height(float(x), float(z))
            vertices.append((x, y, z))
            # Broad tonal changes make the planting rows readable; no random grain noise.
            channel = min(
                np.exp(-((x + 0.34) / 0.11) ** 2),
                np.exp(-((x - 0.34) / 0.11) ** 2),
            )
            crown = max(np.exp(-((x - c) / 0.26) ** 2) for c in (-0.68, 0.0, 0.68))
            shade = 1.0 - 0.10 * channel + 0.035 * crown + 0.012 * np.cos(z * 3.0)
            colors.append((
                int(np.clip(111 * shade, 0, 255)),
                int(np.clip(70 * shade, 0, 255)),
                int(np.clip(40 * shade, 0, 255)),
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

    # Compact soil mass, with its upper surface covered by the sculpted cultivation mesh.
    body = chamfered_box((2.08, 0.19, 2.08), 0.035)
    body.apply_translation((0.0, 0.205, 0.0))
    paint(body, (83, 49, 29), rng, 0.025)
    add_mesh(scene, "soil_body", body)
    add_mesh(scene, "cultivated_soil_surface", make_soil_surface())

    # Four joined timber rails. End rails overlap the long rails to imply real joinery.
    timber = (112, 68, 39)
    timber_side = (101, 60, 35)
    add_beam(scene, "timber_front_rail", (0, 0.19, -1.105), (2.30, 0.30, 0.17), timber, rng)
    add_beam(scene, "timber_back_rail", (0, 0.19, 1.105), (2.30, 0.30, 0.17), timber, rng)
    add_beam(scene, "timber_left_rail", (-1.105, 0.19, 0), (0.17, 0.30, 2.04), timber_side, rng)
    add_beam(scene, "timber_right_rail", (1.105, 0.19, 0), (0.17, 0.30, 2.04), timber_side, rng)

    # Subtle inset grain lines on the visible long-rail top faces.
    grain_color = (82, 48, 29)
    for side, z in (("front", -1.105), ("back", 1.105)):
        for index, x in enumerate((-0.55, 0.05, 0.58)):
            line = chamfered_box((0.34 if index != 1 else 0.22, 0.008, 0.009), 0.003)
            line.apply_translation((x, 0.342, z))
            paint(line, grain_color, rng, 0.015)
            add_mesh(scene, f"wood_grain_{side}_{index}", line)

    # Small timber corner keys sit flush with the frame; no oversized decorative caps.
    for sx in (-1, 1):
        for sz in (-1, 1):
            key = chamfered_box((0.12, 0.055, 0.12), 0.012)
            key.apply_translation((sx * 1.105, 0.365, sz * 1.105))
            paint(key, (132, 82, 47), rng, 0.025)
            add_mesh(scene, f"corner_joinery_{sx}_{sz}", key)

    # Six restrained soil clumps placed on the cultivated surface, not random scatter.
    clump_positions = ((-0.78, -0.52), (-0.58, 0.56), (-0.08, -0.68),
                       (0.16, 0.48), (0.62, -0.35), (0.82, 0.62))
    for i, (x, z) in enumerate(clump_positions):
        radius = 0.027 + (i % 3) * 0.004
        clump = trimesh.creation.icosphere(subdivisions=1, radius=1.0)
        clump.vertices *= np.array((1.35, 0.62, 0.92))
        clump.apply_scale(radius)
        clump.apply_translation((x, soil_height(x, z) + radius * 0.48, z))
        paint(clump, (126, 84, 49), rng, 0.045)
        add_mesh(scene, f"soil_clump_{i:02d}", clump)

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
    })
    return scene


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate WorldForge farming plot Level 1.")
    parser.add_argument("--output", type=Path, default=Path("artifacts/farming_plot_level_01_v02.glb"))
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
