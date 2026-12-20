# WorldForge Asset Factory — Python Plot Generator

This is the first executable slice of the independent asset-production pipeline.
It generates a standalone farming-plot GLB; it does not modify the game scene.

## Requirements

- Python 3.11+
- Packages in `requirements.txt`

Install once:

```bash
python -m pip install -r tools/asset_factory/requirements.txt
```

Generate the reference asset:

```bash
python tools/asset_factory/generate_plot.py --output artifacts/farming_plot_v01.glb
```

Optional deterministic variations:

```bash
python tools/asset_factory/generate_plot.py --seed 23 --output artifacts/farming_plot_seed23.glb
```

Run the structural checks without invoking GitHub Actions:

```bash
python -m unittest discover -s tools/asset_factory -p "test_*.py"
```

## Current scope

- Y-up coordinates and a documented 2.4 × 2.4 world-unit footprint.
- Beveled wooden frame members, sculpted soil beds/furrows, irregular soil clods and restrained corner fasteners.
- Deterministic generation from a seed.
- GLB export plus a JSON sidecar describing dimensions, origin and generator settings.

## Important limits

This is a first generator prototype, not an approved production asset. It has not yet been rendered inside the My Land game or profiled on a mobile device. The visual acceptance decision remains manual: inspect the GLB in the same isometric camera, lighting and on-screen size used by the game. Do not copy its style to other assets until the reference plot passes that review.

The generator uses Python geometry and vertex colors; it does not require Blender. The next iterations should improve the actual silhouette and material response based on the rendered result, not add random detail for its own sake.
