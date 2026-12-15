# Terrain Editor M1 — Acceptance Contract

## Goal
Establish a browser-only, non-AI terrain authoring foundation inside GLM Farm Game. The editor must create real editable geometry and export a reusable GLB asset.

## Scope
- Bounded editable heightfield (32, 48, or 64 samples per side).
- Raise, lower, and smooth brush operations.
- Three.js viewport with orbit and zoom controls.
- JSON project export containing version, dimensions, and height samples.
- Binary glTF (.glb) export for runtime use.
- Responsive layout; desktop is the primary authoring target.

## Non-goals
- AI generation, Blender dependency, cloud rendering, accounts, backend, or marketplace.
- Waterways, procedural vegetation, buildings, plot placement, undo/redo, and terrain painting.
- Claiming mobile authoring parity before touch testing.

## Acceptance checks
1. npm install completes on a supported Node.js version.
2. npm test passes terrain-core tests.
3. npm run build completes without TypeScript errors.
4. npm run dev opens a working 3D viewport.
5. Raise/lower/smooth modify the visible heightfield.
6. Reset restores a flat terrain of the selected dimensions.
7. JSON export contains a valid versioned heightfield.
8. GLB export downloads a binary glTF containing terrain geometry.
9. No backend, paid service, or AI API is required.

## Known limitations
- Terrain boundary is rectangular; island perimeter and sidewall topology are not yet implemented.
- Save exports JSON; project reopening/import is a follow-up.
- No browser automation or device performance result is claimed until executed.
- GLB export and rendering require manual browser verification.

## Architecture
Terrain data is independent from Three.js. The renderer converts the heightfield into geometry; the exporter serializes the generated scene. Game runtime will consume the exported GLB without importing editor UI code.