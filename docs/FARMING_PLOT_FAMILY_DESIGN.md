# Farming Plot Family — Design Contract v1

Status: gameplay rules and shared visual art direction approved; individual models pending visual review.

## 1. Merge rule (locked)

- Two plots of the same level merge into exactly one plot of the next level.
- Plot footprint never changes: 2 × 2 game cells at every level.
- Placement footprint, ground-contact origin, and grid alignment remain identical across levels.
- The merged plot occupies the position selected by the game merge operation; this asset family does not define that gameplay rule.
- Production capacity increases by level. Exact capacity multipliers are a game-balance decision and are deliberately not invented here.

## 2. Separation of concerns

- Plot level changes the plot structure and its visual identity.
- Crop type and crop growth stages are separate assets/layers and must not be baked into plot GLBs.
- Soil remains visibly cultivable at every level.
- Do not communicate level only through color changes, labels, particles, or decorative effects. The silhouette and construction must visibly evolve.

## 3. Shared family constraints

- Same 2 × 2-cell footprint for all levels.
- Y-up coordinates; origin at the center of the ground-contact footprint.
- All geometry must stay within the documented footprint unless a deliberate overhang is documented and accepted.
- Shared camera readability: silhouette and level identity must remain distinguishable at the game's default isometric mobile view.
- **Approved art direction: mature semi-realistic with a restrained fantasy influence.** The plot must read first as a believable, usable agricultural bed, with carefully art-directed proportions, materials, and details that make it visually distinctive as a premium game asset.
- Use natural, convincing materials (especially timber and cultivated soil), rich but controlled colors, believable construction, subtle stylization, soft edge treatment, and intentional lighting response.
- Fantasy influence is limited to tasteful artistic shaping and controlled visual emphasis. It must not turn the asset into a toy, children's illustration, or exaggerated cartoon prop.
- Avoid childish/cutesy styling, toy-like proportions, bright candy colors, excessive ornaments, decorative clutter, and arbitrary fantasy objects such as crystals or mushrooms.
- Also avoid sterile photorealism, flat low-poly placeholders, generic primitive assemblies, and noisy micro-detail. Detail must support form, material, construction, or gameplay readability.
- No crop, seedling, labels, UI badges, or floating level markers in the plot model.
- Keep geometry/material complexity appropriate for multiple plots in a mobile scene.

## 4. Initial visual progression proposal

These are design briefs, not approved final models:

| Level | Working identity | Structural progression |
|---|---|---|
| 1 | Basic cultivated bed | Simple, well-crafted timber retaining frame; rich shaped soil and clear planting rows |
| 2 | Reinforced bed | Same footprint; visibly thicker/stronger timber construction, deliberate metal corner/joinery details, improved soil containment |
| 3 | Masonry-supported bed | Same footprint; stone retaining structure with restrained timber/metal accents; more durable and refined construction |

The levels must look like successive upgrades of one coherent farming system, not unrelated props. Avoid making Level 2/3 merely Level 1 with extra ornaments.

## 5. Asset production sequence

1. Build and review Level 1 alone at game camera distance and lighting.
2. Revise Level 1 until the user explicitly accepts its silhouette, materials, proportions, and readability.
3. Freeze Level 1 as the family reference.
4. Design Level 2 as a clear structural upgrade; review and accept.
5. Design Level 3 using the same family language; review and accept.
6. Only then generalize the generator and produce later levels.

## 6. Acceptance gate

A level is not accepted because its script runs or its GLB exports. Acceptance requires:
- exact shared footprint and pivot contract;
- no clipping, floating parts, or unintended overhang;
- recognizable construction and silhouette at mobile isometric scale;
- coherent materials and lighting response;
- no crop/growth content baked into the plot;
- acceptable geometry/material budget;
- visual review in a representative game scene;
- explicit user approval of the visual result.

## 7. Current status

The existing farming_plot_v01.glb and subsequent procedural iterations are unapproved technical prototypes. Successful export and structural unit tests do not constitute visual approval. Do not use an unapproved model as the family style reference or propagate its design to higher levels.
