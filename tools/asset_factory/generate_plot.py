#!/usr/bin/env python3
"""Deterministic, Blender-free farming plot GLB generator for WorldForge.

Coordinates are Y-up. The asset origin is the center of the ground-contact
footprint. The current footprint is 2.4 x 2.4 world units.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import trimesh


FOOTPRINT = 2.4
GENERATOR_VERSION = "0.1.0"


def _chamfered_box(extents: tuple[float, float, float], bevel: float) -> trimesh.Trimesh:
    """Create a true chamfered cuboid from a convex hull of face/edge/corner points."""
    hx, hy, hz = (v / 2.0 for v in extents)
    b = min(bevel, hx * 0.45, hy * 0.45, hz * 0.45)
    points: list[tuple[float, float, float]] = []
    # Six face centers.
    points += [(sx * hx, 0.0, 0.0) for sx in (-1, 1)]
    points += [(0.0, sy * hy, 0.0) for sy in (-1, 1)]
    points += [(0.0, 0.0, sz * hz) for sz in (-1, 1)]
    # Twelve points on the edges, inset from their ends.
    for sx in (-1, 1):
        for sy in (-1, 1):
            points.append((sx * hx, sy * (hy - b), 0.0))
            points.append((sx * (hx - b), sy * hy, 0.0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            points.append((sx * hx, 0.0, sz * (hz - b)))
            points.append((sx * (hx - b), 0.0, sz * hz))
    for sy in (-1, 1):
        for sz in (-1, 1):
            points.append((0.0, sy * hy, sz * (hz - b)))
            points.append((0.0, sy * (hy - b), sz * hz))
    # Eight clipped corners.
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                points.append((sx * (hx - b), sy * (hy - b), sz * (hz - b)))
    return trimesh.convex.convex_hull(np.asarray(points, dtype=np.float64))


def _paint_faces(mesh: trimesh.Trimesh, base: tuple[int, int, int], rng: np.random.Generator,
                 strength: float = 0.08) -> None:
    variation = rng.uniform(-strength, strength, size=len(mesh.faces))
    colors = np.empty((len(mesh.faces), 4), dtype=np.uint8)
    for channel, value in enumerate(base):
        colors[:, channel] = np.clip(value * (1.0 + variation), 0, 255).astype(np.uint8)
    colors[:, 3] = 255
    mesh.visual.face_colors = colors


def _add_board(scene: trimesh.Scene, name: str, center: tuple[float, float, float],
               extents: tuple[float, float, float], base: tuple[int, int, int],
               rng: np.random.Generator) -> None:
    board = _chamfered_box(extents, bevel=0.035)
    board.apply_translation(center)
    _paint_faces(board, base, rng, strength=0.11)
    scene.add_geometry(board, node_name=name, geom_name=name)


def _soil_mesh(rng: np.random.Generator, resolution: int = 52) -> trimesh.Trimesh:
    xs = np.linspace(-1.04, 1.04, resolution)
    zs = np.linspace(-1.04, 1.04, resolution)
    vertices: list[tuple[float, float, float]] = []
    colors: list[tuple[int, int, int, int]] = []
    for z in zs:
        for x in xs:
            # Three broad raised planting beds with two lower irrigation furrows.
            ridge = 0.0
            for center in (-0.68, 0.0, 0.68):
                ridge += 0.052 * np.exp(-((x - center) / 0.22) ** 2)
            furrow = 0.025 * (
                np.exp(-((x + 0.34) / 0.075) ** 2)
                + np.exp(-((x - 0.34) / 0.075) ** 2)
            )
            cross_swell = 0.006 * np.sin(z * 5.2 + x * 1.7)
            y = 0.275 + ridge - furrow + cross_swell
            vertices.append((x, y, z))
            grain = 3.5 * np.sin(x * 31.0 + z * 7.0) + 2.0 * np.sin(z * 23.0)
            noise = rng.normal(0.0, 2.2)
            shade = grain + noise
            colors.append((
                int(np.clip(119 + shade, 0, 255)),
                int(np.clip(77 + shade * 0.82, 0, 255)),
                int(np.clip(43 + shade * 0.58, 0, 255)),
                255,
            ))
    faces: list[tuple[int, int, int]] = []
    for iz in range(resolution - 1):
        for ix in range(resolution - 1):
            a = iz * resolution + ix
            b = a + 1
            c = a + resolution
            d = c + 1
            faces.extend(((a, c, b), (b, c, d)))
    mesh = trimesh.Trimesh(vertices=np.asarray(vertices), faces=np.asarray(faces), process=False)
    mesh.visual.vertex_colors = np.asarray(colors, dtype=np.uint8)
    mesh.fix_normals()
    return mesh


def _add_clod(scene: trimesh.Scene, index: int, position: tuple[float, float, float],
              scale: tuple[float, float, float], rng: np.random.Generator) -> None:
    clod = trimesh.creation.icosphere(subdivisions=1, radius=1.0)
    perturb = rng.uniform(0.88, 1.12, size=len(clod.vertices))
    clod.vertices *= perturb[:, None]
    clod.apply_scale(scale)
    clod.apply_translation(position)
    palette = (137, 94, 57) if index % 3 else (158, 113, 69)
    _paint_faces(clod, palette, rng, strength=0.12)
    scene.add_geometry(clod, node_name=f"soil_clod_{index:02d}", geom_name=f"soil_clod_{index:02d}")


def build_plot(seed: int = 7) -> trimesh.Scene:
    rng = np.random.default_rng(seed)
    scene = trimesh.Scene()

    # Dark, compact soil body under the sculpted planting surface.
    base = trimesh.creation.box(extents=(2.08, 0.19, 2.08))
    base.apply_translation((0.0, 0.205, 0.0))
    _paint_faces(base, (91, 57, 34), rng, strength=0.045)
    scene.add_geometry(base, node_name="soil_body", geom_name="soil_body")

    surface = _soil_mesh(rng)
    scene.add_geometry(surface, node_name="sculpted_soil_surface", geom_name="sculpted_soil_surface")

    wood = (119, 72, 39)
    # Long rails on X edges, then end rails on Z edges. All remain within footprint.
    _add_board(scene, "frame_front", (0.0, 0.19, -1.105), (2.30, 0.30, 0.17), wood, rng)
    _add_board(scene, "frame_back", (0.0, 0.19, 1.105), (2.30, 0.30, 0.17), wood, rng)
    _add_board(scene, "frame_left", (-1.105, 0.19, 0.0), (0.17, 0.30, 2.04), (108, 65, 36), rng)
    _add_board(scene, "frame_right", (1.105, 0.19, 0.0), (0.17, 0.30, 2.04), (108, 65, 36), rng)

    # Small corner caps and restrained dark fasteners.
    for sx in (-1, 1):
        for sz in (-1, 1):
            cap = _chamfered_box((0.205, 0.075, 0.205), 0.025)
            cap.apply_translation((sx * 1.105, 0.365, sz * 1.105))
            _paint_faces(cap, (151, 99, 54), rng, strength=0.07)
            scene.add_geometry(cap, node_name=f"corner_cap_{sx}_{sz}", geom_name=f"corner_cap_{sx}_{sz}")
            nail = trimesh.creation.icosphere(subdivisions=2, radius=0.022)
            nail.apply_scale((1.0, 0.42, 1.0))
            nail.apply_translation((sx * 1.105, 0.408, sz * 1.105))
            _paint_faces(nail, (67, 68, 64), rng, strength=0.025)
            scene.add_geometry(nail, node_name=f"corner_fastener_{sx}_{sz}", geom_name=f"corner_fastener_{sx}_{sz}")

    # Clods sit on the soil surface, not floating above it.
    for i in range(18):
        x = float(rng.uniform(-0.94, 0.94))
        z = float(rng.uniform(-0.94, 0.94))
        ridge = sum(0.052 * np.exp(-((x - c) / 0.22) ** 2) for c in (-0.68, 0.0, 0.68))
        furrow = 0.025 * (np.exp(-((x + 0.34) / 0.075) ** 2) + np.exp(-((x - 0.34) / 0.075) ** 2))
        y = 0.275 + ridge - furrow + 0.006 * np.sin(z * 5.2 + x * 1.7)
        radius = float(rng.uniform(0.018, 0.042))
        _add_clod(scene, i, (x, y + radius * 0.48, z),
                  (radius * 1.35, radius * 0.72, radius), rng)

    scene.metadata.update({
        "asset_id": "farming_plot_reference",
        "generator": "WorldForge Asset Factory",
        "generator_version": GENERATOR_VERSION,
        "seed": int(seed),
        "coordinate_system": "Y-up",
        "origin": "center of ground-contact footprint",
        "footprint": [FOOTPRINT, FOOTPRINT],
        "units": "world units",
    })
    return scene


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a standalone WorldForge farming plot GLB.")
    parser.add_argument("--output", type=Path, default=Path("artifacts/farming_plot_v01.glb"))
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    scene = build_plot(seed=args.seed)
    exported = scene.export(file_type="glb")
    args.output.write_bytes(exported)

    sidecar = {
        "asset_id": "farming_plot_reference",
        "generator_version": GENERATOR_VERSION,
        "seed": args.seed,
        "format": "glb",
        "coordinate_system": "Y-up",
        "origin": "center of ground-contact footprint",
        "footprint": [FOOTPRINT, FOOTPRINT],
        "expected_use": "My Land farming plot reference asset",
        "status": "prototype_pending_visual_acceptance",
    }
    args.output.with_suffix(".json").write_text(json.dumps(sidecar, indent=2), encoding="utf-8")
    print(f"Exported: {args.output}")
    print(f"Scene geometries: {len(scene.geometry)}")
    print(f"Seed: {args.seed}")


if __name__ == "__main__":
    main()
