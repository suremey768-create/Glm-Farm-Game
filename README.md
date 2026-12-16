# WorldForge Studio

**WorldForge Studio** is an independent, browser-based 3D world-building and low-poly asset-production workspace. It is being developed to create reusable game worlds and asset libraries without requiring Blender, paid cloud services, or AI for core functionality.

The existing terrain editor foundation is retained as the first implementation base. The previous GLM Farm Game product identity is retired; its terrain-editor code and history are preserved as implementation heritage, not as the product direction.

## Product architecture

One integrated studio with two focused workspaces:

- **World Builder** — terrain creation, sculpting, surface painting, scene assembly, and world editing.
- **Asset Factory** — procedural low-poly modeling, material authoring, variants, and asset packaging.

Both workspaces share a project system, asset library, metadata contracts, and export pipeline.

## Core principles

1. Core editing works without AI or external generation services.
2. Keep the editor usable on modest desktop hardware and responsive where practical.
3. Treat asset definitions, placed instances, and player ownership as separate concepts.
4. Preserve stable IDs and versioned project data.
5. Prefer procedural and modular low-poly assets with recorded provenance.
6. Do not claim features are complete without tests and recorded verification.
7. Keep original code, visual identity, and assets; do not copy protected material from reference games.

## Current implementation

The repository contains an early Three.js terrain-editor prototype on the foundation branch. It includes a bounded heightfield, raise/lower/smooth brushes, orbit controls, JSON export, and GLB export. This is a starting point only—not an accepted release of WorldForge Studio.

Known gaps include project reopening/import, undo/redo, terrain surface painting, robust input separation, asset authoring, shared library, world assembly, and verified browser/device testing.

## First milestone: Terrain Editor Foundation

The first usable milestone must support:

- create a bounded terrain project;
- sculpt height up and down and smooth it;
- paint at least the initial terrain surface types in the subsequent terrain milestone;
- save and reopen the project without losing terrain data;
- preserve project and asset IDs;
- export terrain as GLB/glTF;
- pass automated tests and manual browser checks.

The current prototype does not yet satisfy all these acceptance criteria.

## Project memory

Read these files before making architectural changes:

- [Project memory](docs/PROJECT_MEMORY.md) — current truth and next action.
- [Decision register](docs/DECISIONS.md) — approved decisions and supersession history.
- [Technical specification](docs/TECHNICAL_SPEC.md) — architecture and data contracts.
- [Roadmap](docs/ROADMAP.md) — milestones and acceptance gates.
- [Architecture decision records](docs/adr/).

### Memory update rule

Every material decision, milestone result, known limitation, and change in project direction must be recorded in the repository. Never silently overwrite a decision; supersede it with a new dated entry and rationale.

## Local development

Requirements: Node.js 24+ and npm.

```bash
npm install
npm test
npm run build
npm run dev
```

These commands describe the current prototype workflow. Run them in a clean checkout before claiming the branch passes verification.

## Status

**Phase 0 — WorldForge Studio foundation and documentation.** The product direction is approved; the documentation and implementation transition are in progress. No claim is made that the full studio or its first accepted terrain milestone is complete.
