# Architecture

## 1. Architectural direction

Use a modular monolith for the first online release, with a shared domain package and separately deployable web and API applications. Avoid microservices until measured scale requires them.

The web client is the first delivery platform. Telegram Mini App will later be a second client of the same API and domain rules.

## 2. Proposed stack

- Language: TypeScript
- Web tooling: Vite
- 3D rendering: Three.js
- API: Node.js with Fastify
- Validation: a runtime schema library selected during implementation (Zod is the default candidate)
- Tests: Vitest; browser-level tests added when the first playable slice exists
- Persistent online data: PostgreSQL
- Source control and review: GitHub

These are proposed choices, not proof that dependencies have already been installed or tested.

## 3. Monorepo layout

```text
apps/
  web/                 # responsive browser client
  api/                 # authoritative game API
  telegram/            # later Telegram Mini App shell
packages/
  game-core/           # pure domain rules and state transitions
  game-data/           # crop definitions, recipes, balance data
  game-protocol/       # request/response schemas and shared contracts
  game-renderer/       # Three.js scene, camera, picking, rendering
docs/
  adr/
tests/
```

Do not create empty packages solely to make the tree look complete. Add each package when its first real responsibility is implemented.

## 4. Dependency boundaries

- `game-core` must not import Three.js, browser APIs, React/UI frameworks, database clients, or Fastify.
- `game-data` contains validated content definitions; it must not contain player-owned mutable state.
- `game-protocol` defines validated transport contracts; it does not decide game outcomes.
- `game-renderer` converts game state into visuals and user input into domain commands. It must not award items or currency.
- `apps/api` authenticates requests, validates commands, applies domain rules, persists results transactionally, and returns authoritative state.
- `apps/web` renders the world and presents server state. It is never authoritative for inventory, currency, crop completion, or rewards.
- `apps/telegram` will authenticate through Telegram's signed init data and then use the same API. Telegram identity must be verified server-side.

## 5. Domain model — initial concepts

- Player
- Farm
- Plot
- CropDefinition
- PlantedCrop
- InventoryStack
- CurrencyAccount
- Progression
- Transaction / CommandReceipt

A planted crop should record at minimum: stable ID, plot ID, crop definition ID, planted-at server timestamp, expected-ready timestamp or duration, and lifecycle status. The server calculates whether it is ready. The client may display an estimated countdown but cannot submit a trusted completion time.

## 6. Time and economy authority

- Server time is authoritative for crop growth.
- Currency and inventory changes are server-side domain operations.
- Each mutating command must be protected against duplicate delivery using an idempotency key or equivalent command receipt.
- Harvest must atomically validate readiness, update the plot, add inventory, and record the transaction.
- Buy/sell operations must atomically validate balances and update both sides of the transaction.
- Never accept a client-provided balance, item quantity after a reward, crop-ready flag, or authoritative timestamp.

## 7. Persistence and offline behavior

A local-only prototype may use deterministic seeded demo data and browser storage strictly for development. It must be clearly labelled as non-authoritative and must not be mistaken for the online persistence model.

Before public multiplayer accounts or valuable progression are introduced, use server persistence with migrations, backups, and transactional writes. The MVP online slice should use PostgreSQL or a clearly documented temporary development substitute; do not silently rely on browser local storage for production saves.

## 8. Rendering and performance

- Start with a small, bounded farm scene rather than an infinite world.
- Prefer instancing for repeated vegetation and props.
- Use low-poly, original procedural or freely licensed assets with recorded provenance.
- Keep texture sizes and draw calls bounded.
- Avoid expensive post-processing in the initial mobile profile.
- Add chunking/LOD only when profiling shows it is needed; do not add complexity without measurements.
- Test on the user's low-resource target device and at least one representative mobile browser.

A 60 FPS target is desirable, not a claim. Record device, browser, scene size, resolution, and measured frame-time distribution before making performance claims.

## 9. Security baseline

- Validate all input at the API boundary.
- Authenticate and authorize every player-owned mutation.
- Derive player identity from the authenticated session, not a request body field.
- Use database transactions for multi-record economy changes.
- Rate-limit sensitive mutations.
- Keep secrets server-side.
- Log auditable economy events without storing unnecessary personal data.

## 10. Deployment strategy

The project follows the **Zero-Cost Until Revenue** policy recorded in ADR 0002.

- Before the first game revenue, use only hosting and infrastructure plans that are genuinely free for the intended use. Do not incur paid hosting, database, storage, or operational subscriptions.
- The initial deployment candidate is a static web host/CDN plus a serverless or edge API and a free PostgreSQL tier. The exact providers must be selected only after current terms, quotas, commercial-use eligibility, inactivity behavior, backup options, and data-export paths are checked.
- Keep the static client, API, and database independently deployable. Keep domain rules and persistence interfaces provider-neutral so the API and database can be migrated without rewriting game logic.
- Do not assume free tiers are permanent, production-grade, or guaranteed to meet a target concurrency. Measure request volume, CPU time, database connections/compute, storage, bandwidth, cold starts, and error rates under representative load.
- Before public release, document free-tier limits, operational risks, backup/restore procedure, and a tested migration path. Never promise uninterrupted service or a player capacity based only on published request quotas.
- After the first revenue, do not automatically spend all proceeds on hosting. Upgrade only when available revenue can sustainably cover the server, database, backups, monitoring, and any required migration. Preserve a cash buffer and migrate player data with integrity checks.
- If a free provider's terms prohibit the intended commercial use, or its reliability/data-loss risk is unacceptable, do not use it for the public commercial release; reassess the launch scope or wait until a compliant option is affordable.

Hosting choices are operational decisions and must not leak into `game-core` or the game protocol.
