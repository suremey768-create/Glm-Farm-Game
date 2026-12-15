# GLM Farm Game

A browser-first, mobile-friendly 3D farming and progression game inspired by the broad gameplay loop of Chainers Farm. The project will use original code, art direction, assets, names, writing, and economy.

## Product direction

- **First platform:** responsive web.
- **Next platform:** Telegram Mini App using the same game rules, account data, and API.
- **Core loop:** prepare land → plant crops → wait for server-validated growth → harvest → sell or process resources → expand the farm.
- **Initial release principle:** one complete, testable gameplay slice before adding breadth.
- **Initial economy:** virtual, closed-loop game currency only. No crypto, NFTs, cash-out, or player-to-player marketplace in the MVP.

## Current implementation branch

The project baseline on `main` contains product and architecture documentation. The first browser implementation is being developed on `feat/farm-terrain-editor-m1`.

### Terrain Editor M1

A browser-only, non-AI terrain authoring foundation built with Vite, TypeScript, and Three.js.

- Editable heightfield with raise, lower, and smooth brushes.
- Orbit camera and zoom.
- JSON heightfield project export.
- Binary GLB terrain export.
- No Blender, AI API, backend, or paid service required.

See [Terrain Editor M1 acceptance contract](docs/terrain-editor/M1-acceptance.md).

Run locally:

```bash
npm install
npm test
npm run build
npm run dev
```

M1 is not accepted until tests/build and manual browser checks are run. Known limitations are recorded in the acceptance contract.

## Documentation

- [Product vision](docs/PRODUCT_VISION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [MVP scope and acceptance](docs/MVP.md)
- [ADR 0001 — platform and architecture](docs/adr/0001-platform-and-architecture.md)
- [ADR 0002 — zero-cost hosting until revenue](docs/adr/0002-zero-cost-hosting-until-revenue.md)

## Non-goals for the MVP

- Blockchain, NFTs, tokens, or real-money rewards
- Player-to-player trading or an open marketplace
- Guilds, global events, PvP, or a shared persistent world
- Large-scale procedural worlds
- A general-purpose game engine or game studio
- Copying Chainers' protected branding, assets, code, text, or distinctive presentation

## Development rules

1. Keep gameplay rules independent of rendering and UI.
2. Treat the server as authoritative for accounts, inventory, currency, crop timers, and rewards once online gameplay is introduced.
3. Use deterministic, validated domain operations; never trust client-submitted balances or timestamps.
4. Prefer small milestones with explicit tests and evidence.
5. Keep the web client usable on low-end mobile hardware.
6. Do not claim a feature is complete unless it is implemented and verified.
