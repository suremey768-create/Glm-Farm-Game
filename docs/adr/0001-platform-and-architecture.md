# ADR 0001: Web-First, Shared-Core Game Architecture

- **Status:** Accepted
- **Date:** 2026-12-16
- **Decision owners:** Project owner
- **Scope:** Initial product and technical architecture

## Context

The game is intended to provide a Chainers-Farm-like farming and progression experience. The first delivery target is both web and Telegram, with web explicitly first. Development must remain feasible with zero initial capital and low-end hardware.

Building separate web and Telegram games would duplicate gameplay rules, persistence, security checks, and testing. Starting with a general-purpose engine or a large multiplayer world would create substantial risk before the core loop is validated.

## Decision

1. Ship the first playable version as a responsive browser game.
2. Keep gameplay/domain rules in a platform-independent TypeScript package.
3. Add Telegram Mini App later as a second client of the same API and account model.
4. Use Three.js for the initial 3D renderer.
5. Keep the first world bounded and small.
6. Use a modular monolith for the initial API rather than microservices.
7. Keep the initial economy virtual and closed-loop; exclude crypto, NFTs, cash-out, and real-money rewards.
8. Prioritize a complete farming loop over feature breadth.

## Consequences

### Positive
- Gameplay rules are implemented and tested once.
- Web can be validated before Telegram integration.
- Rendering can evolve without rewriting domain rules.
- The initial scope is compatible with incremental development and limited hardware.

### Negative / trade-offs
- The shared API and authentication layer still require server operations and maintenance.
- Web-first work may require adaptation for Telegram viewport and lifecycle constraints later.
- Three.js and browser performance still need measurement on target devices.
- The MVP will not include social and marketplace features that contribute to the breadth of larger farming games.

## Rejected alternatives

- **Telegram-first:** rejected because it couples initial validation to Telegram-specific integration and lifecycle constraints.
- **Separate web and Telegram implementations:** rejected due duplicated logic and inconsistent economy/security risk.
- **Full game engine / studio first:** rejected because it delays a playable product and exceeds the initial resource envelope.
- **Blockchain economy in MVP:** rejected because it adds security, legal, and operational complexity before core retention is validated.

## Revisit triggers

Revisit this ADR if:
- target-device testing shows Three.js cannot meet the required visual and interaction quality;
- Telegram distribution constraints materially change the product strategy;
- measured player scale requires service decomposition;
- user research demonstrates that the core farming loop needs a materially different structure.
