# MVP Scope and Acceptance Criteria

## 1. MVP objective

Deliver one complete farming progression loop in a responsive browser game. The MVP is not a general-purpose engine and is not a full clone of another product.

## 2. In-scope features

### World and interaction
- One small, bounded farm scene.
- Isometric/three-quarter camera with pan and zoom; rotation may be added only if touch usability remains clear.
- A 3x3 starter plot grid.
- Clear visual states: empty, planted/growing, ready to harvest, locked.
- Tap/click plot selection and accessible UI feedback.

### Farming
- Three initial crop definitions, introduced incrementally.
- Planting consumes the required seed.
- Growth uses server-authoritative time in the online slice.
- Harvest is available only when the server confirms readiness.
- Harvest adds the correct item quantity and returns the plot to an available state.

### Economy and progression
- Inventory with stack quantities.
- One system/NPC sell interface with fixed, documented prices.
- One virtual currency.
- Basic player level or progression points.
- One simple expansion unlock after the basic loop is stable.
- One production building/recipe is stretch scope, not a blocker for the first complete loop.

### Account and persistence
- Basic account/session flow for the online MVP.
- Farm and inventory persist across browser sessions.
- Server-side validation and idempotency for all economy mutations.

## 3. Explicitly out of scope

- Telegram client (planned after web MVP).
- Player-to-player marketplace, gifting, or trading.
- Blockchain, NFTs, tokens, cash-out, or real-money rewards.
- Animals, breeding, combat, PvP, guilds, and shared-world simulation.
- Seasonal events and complex quest chains.
- Large open world or unlimited farm size.
- AI-generated live gameplay decisions.
- Cosmetic shop or monetization.

## 4. Milestones

### M0 — Definition and repository baseline
Deliverables: product vision, architecture, MVP scope, ADR, and development rules.
Acceptance:
- All scope boundaries are explicit.
- Web-first / Telegram-later decision is documented.
- Rendering is separated from domain rules.
- Online authority and persistence risks are documented.
- No implementation is falsely reported as complete.

### M1 — 3D farm foundation
Deliverables: runnable web app, bounded ground, 3x3 plots, camera controls, plot picking, responsive layout.
Acceptance:
- Runs with documented commands on a clean install.
- No critical console errors during normal interaction.
- All nine plots can be selected reliably by mouse and touch.
- Camera gestures do not accidentally scroll the page during gameplay.
- Scene remains usable on the agreed low-end device profile.
- Tests cover plot coordinate mapping and selection logic.

### M2 — Complete farming loop
Deliverables: crop definitions, planting, growth state, harvest, visible crop stages.
Acceptance:
- Invalid planting is rejected.
- Seed consumption occurs exactly once.
- Crop readiness is derived from authoritative timestamps in online mode.
- Harvest cannot be repeated to duplicate rewards.
- Reloading or reconnecting does not reset crop progress.

### M3 — Inventory and shop
Deliverables: inventory, sell interface, virtual currency, transaction history.
Acceptance:
- Every purchase and sale is validated server-side.
- Replayed commands do not duplicate currency or items.
- Balance and inventory remain consistent after refresh/relogin.
- Economy values are documented and covered by tests.

### M4 — Progression and content
Deliverables: progression, unlock, and optionally one production recipe/building.
Acceptance:
- Unlock conditions are enforced by the domain layer.
- Progress survives relogin.
- No client-side shortcut can grant progression.

### M5 — Web MVP hardening
Deliverables: error handling, loading states, basic telemetry, backup/migration notes, mobile usability review.
Acceptance:
- A new player can complete the core loop without developer intervention.
- Failure and retry paths do not duplicate mutations.
- A restore procedure is documented and tested.
- Known limitations are recorded.

### M6 — Telegram Mini App
Deliverables: Telegram web app shell and verified Telegram authentication.
Acceptance:
- Telegram init data is verified server-side.
- Telegram user identity maps to the same player account model.
- The same farm is available on web and Telegram.
- No separate gameplay implementation or duplicate economy exists.

## 5. Definition of done

A milestone is done only when:
1. The feature exists in the repository.
2. Relevant automated tests pass.
3. The app is run and manually checked where visual/input behavior is involved.
4. Actual commands and results are recorded.
5. Limitations and untested cases are disclosed.
6. The change is committed on a milestone branch and reviewed before merging.

Generated code or a successful build alone does not prove gameplay correctness.
