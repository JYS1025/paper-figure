# Draw the scientific argument

Set the target dimensions first. A reader should be able to tell what varies, what is held constant and what the procedure produces before reading the caption. If two layouts seem equally plausible, compare quick code renders of the most demanding region at the final scale. Keep the one that makes a mistaken reading harder.

## Give space to the mechanism

Find the smallest concrete example that exposes the contribution. An eight-node graph can show exactly which edges become a weight of two. A long rectangle called “graph pooling” cannot show that correspondence. Use the actual geometry of the domain, including cross sections, bands, coordinate systems, vector fields, stacks, masks, rays, branches and nested structures. Use conventional boxes for real modules and interfaces.

For structures with several plausible readings, pick the relevant [design pattern](design-patterns.md). Separate the identity of an item from its position. A mask may preserve slots, a packed representation may remove gaps, and restoration may need the original index. Match coordinates only where the underlying relation justifies them. For a supplied exemplar, [extract the decision and test it](learn-from-figures.md).

Draw the main relationship before adding callouts. Use distance, common baselines and alignment to group elements. Consolidate repetitive annotations into one local legend. Keep the caption's explanation in the caption. Put essential conditions, units, direction, reference, scale and short labels next to their marks. Use panel letters when the paper refers to panels. Choose nesting, symmetry or a shared axis when that explains more than a left-to-right chain.

## Work in physical units

For a canvas of width `W` user units printed at `M` mm, convert a target `p` pt to `p × W × 25.4 / (72 × M)` user units. This applies to type, stroke weights and spacing. Check the actual PDF inclusion width and any crop. Figure margins count toward scaled width. The helper's `f.pt(p)` performs this conversion.

Use the destination's current instructions or supplied template. These are examples for specific venues. They illustrate why a single style preset is insufficient.

| Destination | Dimensions | Type and line treatment |
|---|---|---|
| Nature | [89 or 183 mm wide, up to 170 mm high](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/) | [5–7 pt editable sans-serif text, 8 pt bold upright lowercase panel letters](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/). Check [production requirements](https://www.nature.com/nature/for-authors/final-submission) for stroke weights |
| IEEE conference guidance | [88.9 or 182 mm wide](https://conferences.ieeeauthorcenter.ieee.org/write-your-paper/improve-your-graphics/) | [Approximately 9–10 pt lettering](https://conferences.ieeeauthorcenter.ieee.org/write-your-paper/improve-your-graphics/). Check the particular conference and template |

With no venue specified, try 89 mm for a compact drawing or 178 mm for a wide comparison. Start around 8–9 pt for labels and 0.5–0.9 pt for structural lines. Adjust for the typeface, visual load and manuscript. Reduce redundancy or split panels before reducing essential labels. Use a small set of sizes, align baselines and reserve emphasis for real hierarchy. A carefully aligned plot may need little variation in weight.

Choose [color and type together](type-and-color.md) for the densest region. In the [side-by-side proof](../assets/type-color/index.html), hold one variable fixed before mixing palettes and fonts.

## Choose a visual hierarchy

These are measurements of specific paths in the [source PDFs](reference-cards.md#atlas-sources), before transparency and compositing. They illustrate different ways to get separation. Choose the one that protects the scientific distinction. Recalculate sizes for the new document.

| When the drawing needs… | What the source does | Try this at the target width |
|---|---|---|
| Flow stronger than enclosures | MAE Fig. 1 uses the same `#808285` for a 0.396 pt module outline and a 0.792 pt arrow. | Draw one quiet boundary and a stronger connector in the same ink. Follow the connector through a close pass. A heavier arrowhead must still fit. |
| A dense grid that recedes | CLIP Fig. 1 has 0.449 pt strokes for a grid `#999999`, encoder `#82B366` and link `#4D4D4D`. | Keep weight constant, darken the link and check the grid still resolves in grayscale. Avoid drawing shared cell borders twice. |
| Nested blocks with clear outer scope | Mamba Fig. 3 uses black strokes of 0.514 pt inside, 0.770 pt for a connection and 1.156 pt for the frame. | Use a compact weight progression if enclosure matters. If the frame draws more attention than the change between variants, lighten or remove it. |
| A sparse exception in a dense table | Kilosort4 Fig. 5 pairs a 0.25 pt matrix boundary with a 1.386 pt red deletion mark. | Reserve a strong, shaped mark for the intervention. Reduce repeated dividers first. Make the intervention distinguishable without hue. |
| A bridge between two panels | FlashAttention Fig. 1 repeats HBM `#58A24E` and SRAM `#F38E27` in two views. Timing bars switch to `#4E79A7`. | Reuse the entity key only where it still names that entity. Label the new measure at its axis. Trace a single object, then read one bar without the original key. |

Try the same set encoder with [weight contrast](../assets/line-styles/weight.svg), [equal weight and different inks](../assets/line-styles/tone.svg) or [strong outer scope](../assets/line-styles/frame.svg). Geometry, arrowhead dimensions, fills of the cells and all text are fixed. We assign each measured path to analogous roles in a new diagram. The MAE boundary doubles as grid and frame, CLIP's encoder ink serves both frame and modules, and Mamba's projection outline serves the internal grid. The page-level rules and letterforms of those papers are outside this experiment.

Run `python3 examples/line_styles.py NEW_FOLDER`. The [program](../examples/line_styles.py) maps `data-pen` to the stroke and `data-paint` to the arrowhead. Each role in [line-styles.json](../examples/line-styles.json) stores color, printed points and the sampled path's bounds in percentages of its original crop. Use `pt × W × 25.4 / (72 × M)` if your canvas is not in points. If the thin boundary disappears or the outer box dominates, adjust it before styling the full figure.

Keep style values by role, for example `guide`, `flow`, `enclosure` and `selected`. Start with one distinction. Proof a dense detail, a plain label and one important exception together at final width. Check both a color and grayscale render before propagating the choice.

## Encoding and finishing

- Keep a stable mapping from entities to hue, stroke pattern or symbol across linked panels. When a new variable needs its own mapping, make the boundary explicit and give it a local legend. Use sequential lightness for ordered values and a diverging scale only around a meaningful center. Label units, limits, saturation and missing data. Pair color with shape, number, texture or position for distinctions that must survive grayscale.
- Keep the principal structure strongest. Fade construction lines before fading labels. A few purposeful accents work well. The [color books](color-books.md) are optional swatches. Respect established colors and accessibility.
- Distinguish an information-flow arrow, an undirected relation, a dimension line and a callout leader. Place arrowheads on visible boundaries. Keep connectors away from text. Use explicit junctions for joins and reserve a lane for feedback.
- Save detail for regions that explain something. Remove unrelated shadows, frames, logos, decorative icons, redundant stage numbers and redundant headings. Leave enough edge space for ascenders, arrow tips and print trimming.
- For a supplied specimen or microscopy panel, preserve aspect and provenance. Align scale bars, insets, annotations and channels with the actual source. For data plots, keep the plotting code, units, processing choices and uncertainty definitions. Never infer measurements by decorating a schematic.

Use [reference cards](reference-cards.md) if an unfamiliar visual convention needs a precedent. Prefer the user's manuscript. Borrow ideas about how a relation is expressed and draw an original composition. No literature search is required for routine figure layout.
