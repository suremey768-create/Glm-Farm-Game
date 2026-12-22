# Farming Plot — Level 1 Visual Brief

Status: visual concept direction approved by the user; production GLB not yet approved.

## Approved visual concept

The user approved the overall form shown in the Level 1 concept reference: a square, raised cultivated bed with a sturdy natural-timber retaining frame and a rich, visibly shaped soil surface. This approval is for the overall design direction and proportions only; it is not approval of a generated 3D model.

The intended art direction is mature semi-realistic with restrained fantasy influence. The asset must look like a believable, usable agricultural bed rendered to a polished professional game-art standard, not a toy or children's illustration.

### Keep from the concept

- Clear square raised-bed silhouette.
- Sturdy timber retaining frame with crafted beam profiles and credible corner joinery.
- Natural wood character, restrained weathering, and visible but controlled construction detail.
- Rich cultivated soil with broad, readable ridges and subtle furrows/channels.
- Warm, natural, balanced material colors and soft, believable lighting response.

### Exclude from the plot asset itself

- Grass, ground cover, rocks, dirt scatter, or any environmental dressing outside the 2 × 2 footprint.
- Sprouts, seedlings, crops, seeds, or growth-stage elements inside the soil. Crop content remains separate game assets/layers.
- Decorative clutter, fantasy props, labels, tools, UI elements, or floating level markers.

The concept image is a visual direction reference, not a literal modeling specification. Geometry must follow the technical constraints below.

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
5. Does the asset fit the approved mature semi-realistic, mildly stylized art direction?
6. Are all environmental dressing and crop/growth elements excluded from the plot GLB?

Level 1 is the family reference only after the user explicitly approves the finished 3D asset. Levels 2 and 3 must not be built by merely adding ornaments to an unapproved Level 1.
