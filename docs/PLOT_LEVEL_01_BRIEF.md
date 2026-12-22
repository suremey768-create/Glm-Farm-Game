# Farming Plot — Level 1 Visual Brief

Status: production brief; model not yet visually approved.

## Design intent

A compact, carefully built starter farming bed. It should feel like a real, usable piece of farm equipment made by a craftsperson, not four plain cubes around a flat brown square.

## Silhouette and construction

- Square 2.4 × 2.4 world-unit footprint, Y-up, origin centered at ground contact.
- A low, sturdy timber retaining frame with clearly shaped beams and softened/chamfered edges.
- Corner joinery should read as intentional construction; avoid oversized caps or obvious decorative bolts.
- The frame must remain visually secondary to the usable soil surface.
- Soil should have a convincing cultivated profile: broad, readable planting ridges and shallow irrigation channels, not repeated sharp spikes or a noisy bumpy surface.
- Keep the bed open and visibly plantable. No plants, seeds, crops, signs, tools, or UI elements.

## Materials

- Timber: warm, slightly weathered natural wood with restrained variation and readable beam faces.
- Soil: rich dark warm earth, with subtle tonal variation; no speckle noise as a substitute for surface form.
- Avoid shiny/plastic wood, uniformly orange-brown surfaces, and excessive black metal accents.

## Camera/readability

- Must read clearly from the default isometric game camera and at mobile on-screen size.
- The outer frame, soil area, planting ridges, and irrigation channels must remain visually separable.
- Avoid detail that disappears at game scale or creates visual clutter.

## Technical constraints

- Exact same footprint and pivot contract as all future plot levels.
- Keep all geometry inside the 2.4 × 2.4 footprint.
- Keep crop and growth stages as separate game assets.
- Export standalone GLB plus JSON metadata.
- Record mesh, triangle, and material counts; do not claim mobile performance without profiling.

## Review checklist

1. Does the silhouette look like a finished game asset rather than a blockout?
2. Does the wood look like constructed timber rather than plain rectangular bars?
3. Is the soil shape readable without excessive noise?
4. Can the player distinguish the soil area from the retaining frame at mobile scale?
5. Does the asset fit the chosen semi-realistic, mildly stylized art direction?

Level 1 is the family reference only after the user explicitly approves it. Levels 2 and 3 must not be built by merely adding ornaments to an unapproved Level 1.