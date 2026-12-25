# Choose the relationship the reader must recover

Use the relevant row or section when it changes a design decision. The examples come from visual study of 138 curated figures across 75 papers. They are interpretations of selected work. Frequency in this collection cannot establish quality, house style or causation. The figure numbers refer to the [editions studied](reference-cards.md#atlas-sources).

| The hardest question | Sections to try |
|---|---|
| Which item survived? What repeats or changes? What runs? | [Identity](#identity) · [Expand](#expand) · [Variant](#variant) · [Scope](#scope) |
| What does this become? What does this region represent? | [Translate](#translate) · [Geometry](#geometry) · [Planes](#planes) · [Detail](#detail) |
| What can be compared? When? Relative to what? | [Grid](#grid) · [Event](#event) · [Delta](#delta) · [Facets](#facets) |
| How do the views support one another? | [Join](#join) · [Matrix](#matrix) · [Maps](#maps) · [Claim](#claim) |

Choose by the mistake a reader might make. Build the comparison in coordinates or data structures before styling. Combine decisions when the science demands it. Discard any precedent that implies an unsupported fact. Once the relationship is settled, choose a [visual hierarchy](visual-design.md#choose-a-visual-hierarchy) that survives reduction.

Each section links to an original editable SVG with synthetic data. Inspect just the relevant file. To adapt the construction, take its named function from [patterns.py](../examples/patterns.py). Run `python3 examples/patterns.py NEW_FOLDER grid join` to build two studies, or omit the names to build all. These small illustrations isolate one decision at 88.9 mm. Choose the layout and styling anew for a full figure.

## Mechanisms

### Identity

VGGT Fig. 2 gathers the added camera tokens separately while patch colors retain frame identity. MAE Fig. 1 **changes spacing** when it packs visible patches and restores missing positions later. Keep identity and state independent. Use an ordered list of source IDs to generate packed positions, then scatter back by original index only where the method does so. Leave holes visible when adjacency matters. Trace one retained item, one omission and any insertion. Distinguish masked, missing and measured zero. [Track an omitted slot (SVG)](../assets/design-patterns/identity.svg).

### Expand

ViT Fig. 1 expands one repeated block. GNS Fig. 2 nests message steps inside one state update. Whisper Fig. 1 expands a short input sequence into its conditional grammar. Keep a complete overview path and give the inside of one unit enough room. Match boundary names and ports. Use plain leaders or a divider for explanatory detail and arrowheads for real dependencies. Hide the detail. The overview must still work. Locate the repeat count, tying rule and bypass endpoint independently. [Open one residual update (SVG)](../assets/design-patterns/expand.svg).

### Variant

Mamba Fig. 3 aligns input and output ports across alternative blocks. DiT Fig. 3 dims two alternatives. Reuse port coordinates and common baselines, vary only the actual operators and branches. For equal comparisons retain legible labels on every alternative. To feature one design, lighten context before touching text. Cover the added path and check what remains. Different depths may need different heights. Never draw an intervening flow arrow merely to show the reader where to look next. [Compare shift and scale (SVG)](../assets/design-patterns/variant.svg).

### Scope

Flamingo Fig. 3 marks frozen modules that still carry signals. Dreamer Fig. 1 changes access to observations across regimes. AlphaTensor Fig. 2 closes a loop with different payloads on either side. Put status **on** the module, phase boundaries **around** the affected region and carried state **on** the return path. Check what still runs when training-only parts disappear. Draw a loop only if something returns. A repeated unit alone says nothing about shared weights. [Read which weights change (SVG)](../assets/design-patterns/scope.svg).

## Space and representation

### Translate

CLIP Fig. 1 keeps the text axis while the image batch becomes one query and candidates acquire a different meaning. In pixelSplat Fig. 3 a ray, a distribution and a spatial sample share an identity. D4RT Fig. 1 decodes separate queries against one scene. Carry a short key, shape or stable hue through each change of representation. Restate units and cardinality at the boundary. Trace an off-diagonal pair or a sample away from the mode. Use a group boundary where the correspondence stops being one-to-one. [Follow one event into a bin (SVG)](../assets/design-patterns/translate.svg).

### Geometry

Swin Fig. 1 contrasts sampling grids, Mip-NeRF Fig. 1 changes a ray sample into a volume and Diffusion Policy Fig. 1 contrasts a scalar field with directions. Construct the common origin, view transform and domain once. Then draw the actual support of the operation. Use quiet construction lines and emphasize what changes. Superpose the reference points mentally. A camera change, unexplained thickness or decorative perspective must not supply the apparent effect. State when scale is schematic. See the [two spatial views](../examples/neighborhoods.mjs) for a single transform and a computed boundary. [Compare two stencils (SVG)](../assets/design-patterns/geometry.svg).

### Planes

Reef Cover Fig. 1 assembles different observations around a map. STAM Fig. 2 moves between section orientation, magnification and multiple sources. Name what the stacking axis means. Project corresponding footprints consistently. Distinguish changing section, channel and zoom with orientation cues, local scales and labels. Can the reader identify which view is physically co-located? For a change of variable alone consider [Maps](#maps) instead of an exploded stack. [Match two elevations (SVG)](../assets/design-patterns/planes.svg).

### Detail

Humans in 4D Fig. 1 pairs each detection with its reconstruction. Marigold Fig. 1 expands a **subset** of outputs. Store scene, frame, native crop and transformation with each asset. Generate matched crops from the same region when registration is valid. Connect selected details to their exact parent, remap overlays and recalculate scale bars. Check one landmark in both directions. Use separate views if alignment is unknown. If time is composited, label it so it cannot be mistaken for a count. [Recover the scale of an inset (SVG)](../assets/design-patterns/detail.svg).

## Comparisons

### Grid

TokenVerse Fig. 7 crosses poses with lighting. Each interior tile has two factors. ControlNet Fig. 7 puts multiple samples below each condition without establishing a common row identity. For a true cross, use named row and column keys and leave unsampled combinations explicitly absent. For repeats, group within condition and avoid implied seed or subject pairing. For input/output pairs, make the within-pair gutter smaller than the between-pair gutter. Read a tile from its margins alone. [Distinguish a cross from unpaired samples (SVG)](../assets/design-patterns/grid.svg).

### Event

ALOHA Fig. 4 anchors photos to a time trace. Dreamer Fig. 5 shows milestones on a maximum trajectory beside an average. Video Depth Anything Fig. 1 folds time across two strips. Compute leaders from the same transform as the trace. Move the label or photo while keeping its endpoint fixed. Distinguish a point, interval, example run and aggregate. If time is ordinal use ordered frames. At any fold check the last time before and first time after it. [Attach two times to a trace (SVG)](../assets/design-patterns/event.svg).

### Delta

CLIP Fig. 4 ranks signed changes around zero. ConvNeXt Fig. 2 organizes interventions by step but uses a truncated accuracy axis and a second unit. Keep the helpful order, both model regimes and the rejected-step hatch. Use signed marks from zero for differences, dots on a labeled narrow scale for absolute levels, and a separate aligned scale for cost. State the subtraction order, denominator, units and whether larger is better. Recompute a gain, a loss and the reference. Percent change and percentage points answer different questions. [Recover percentage points and time (SVG)](../assets/design-patterns/delta.svg).

### Facets

Pangu-Weather Fig. 2 repeats lead time across variables. Aurora Fig. 4 aligns lead-time rows while regional groups differ in width. Even with the same color scale, each Aurora column uses a potentially different set of forecasts. Compare against its own reference. Ranking the other models across columns is unsupported. Share a scale only across comparable quantities and transforms. Keep method identity stable. Relabel local units, direction, logarithms and unequal limits where they change. Invert the same screen position in two panels. If the values differ, make that clear. Avoid comparing slopes across differently scaled panels. [Invert two local scales (SVG)](../assets/design-patterns/facets.svg).

## Linked views

### Join

ReVISit 2 Fig. 4 aligns stimuli and response distributions by row. Kilosort4 Fig. 5 turns modification rows into columns and inserts a baseline. Join by condition ID before placing marks. If a common row is impractical, repeat a short key on both views. A baseline belongs to the measured table even if it has no intervention row. Reorder the source records. Check a middle condition, the reference and a missing result. Missing outcomes must not shift adjacent entries. In the [tracking example](../examples/tracking/draw_tracking.py), reversing both tables must leave every label, bar and dot in place. [Locate a missing result (SVG)](../assets/design-patterns/join.svg).

### Matrix

Rastermap Fig. 2 shares rows with the right-hand profiles and time with the bottom events. FlyWire Fig. 4 puts categories on matrix margins and quantities inside. Compute row and column maps separately. Share only the relevant map with each adjacent summary. Put directional labels next to the axes. Reserve a separate key for categorical strips. Reverse an off-diagonal pair to test direction. Permute one axis and verify that only its dependents move. [Reverse a transition (SVG)](../assets/design-patterns/matrix.svg).

### Maps

Canopy height Fig. 2 uses the same geography and different scales for height and uncertainty, both in metres. Global Fishing Watch Fig. 2 shares class colors across regions with different totals. Decide spatial registration separately from value normalization. For shared quantities, use identical transforms, limits and missing-value treatment. For different quantities give each a named scale. Check one coordinate and one numerical value independently. Label clipping, local scale bars, population totals and fractions as applicable. [Look up the same region twice (SVG)](../assets/design-patterns/maps.svg).

### Claim

FlashAttention Fig. 1 bridges storage and computation with color, then starts a distinct timing axis. AlphaFold Fig. 1 separates aggregate, examples and mechanism. Segment Anything Fig. 7 changes evaluation subsets across panels. Allocate space by the hardest comparison at print size. Put the bridge to the next view near the shared edge. Explicitly reset keys and denominators when their scope changes. Cover the showcase image. The aggregate conclusion still needs its own evidence. Remove a panel that adds no new support. [Check one trial against six (SVG)](../assets/design-patterns/claim.svg).
