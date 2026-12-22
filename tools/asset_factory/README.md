# WorldForge Asset Factory — Python Plot Generator

The generator creates standalone GLB farming plots and does not modify the game scene.

## Requirements

- Python 3.11+
- Packages listed in `requirements.txt`

Install dependencies once:

```bash
python -m pip install -r tools/asset_factory/requirements.txt
```

## Generate Level 1

```bash
python tools/asset_factory/generate_plot.py --output artifacts/farming_plot_level_01_v02.glb
```

Optional deterministic seed:

```bash
python tools/asset_factory/generate_plot.py --seed 23 --output artifacts/farming_plot_level_01_seed23.glb
```

Run structural tests locally (no GitHub Actions required):

```bash
python -m unittest discover -s tools/asset_factory -p "test_*.py"
```

## Level 1 v0.2 scope

- Fixed 2.4 × 2.4 world-unit footprint; Y-up; origin at ground-contact center.
- Four bevelled timber retaining rails with subtle joinery and restrained grain accents.
- Cultivated soil surface with three broad planting crowns and two shallow irrigation channels.
- Crop and growth-stage assets are deliberately excluded.
- Deterministic generation and JSON sidecar metadata.

## Acceptance status

Level 1 v0.2 is a visual prototype pending user review. Successful export and structural tests do not mean visual approval. Review it at the game's default isometric camera and mobile on-screen scale before building Level 2 or Level 3. Do not treat the previous v0.1 prototype as the family reference.

## Family contract

All plot levels retain the same 2 × 2-cell gameplay footprint and ground-contact pivot. Two plots of the same level merge into one plot of the next level. Plot level changes structure and production tier; crops and growth stages remain separate.