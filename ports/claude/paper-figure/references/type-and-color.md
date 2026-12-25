# Choose color and type together

For a venue, named preset or reusable combination, [choose and save a style](style-books.md). The [offline catalog](../assets/style-books.html) filters by publication and figure type.

Decide which marks should draw the eye first and which need to be read precisely. Use the manuscript and supplied visual identity first. For a new drawing, try the longest label, the smallest signed value, one index, the most saturated area and a quiet neighbor together at the intended print width. Spend space on the comparison the reader must make.

## Assign ink by job

- **Identity across panels.** Use a stable hue, shape and short key for each recurring entity. VGGT Fig. 2 preserves the three frame colors while a separate dark token joins every frame. The three frame fills have similar brightness. Preserve another cue if the reader must track an item after reordering.
- **Structure.** For dense blocks, use pale fills with dark outlines, text and symbols. Mamba Fig. 3 has three nearly equal-lightness fills. In monochrome the operation symbol, silhouette and printed name carry the distinction. For an optional path or context box, lighten its area or boundary before lightening small type.
- **Emphasis.** The darker blue of a frozen module in Flamingo Fig. 3 occupies a small area inside a very pale field. A dark color on the largest item can imply importance. Compare the colored and grayscale versions and ask whether the largest item should actually win. If two hypotheses have equal standing, give them comparable emphasis.
- **Quantities.** Define the scale, units, limits, missing values and any midpoint separately. A categorical palette cannot replace a quantitative color scale. For text over a heatmap, compare dark and light ink on each *rendered* cell. Kilosort4 Fig. 5 switches between them. Inspect intermediate tones and minus signs. Move the value outside if neither choice works. Keep photograph and measurement colors intact.
- **Direct labels.** Matching a label to a mark saves a legend lookup only if it remains readable. CLIP Fig. 4 couples bar and number colors with explicit signs and a zero line. If the green number fades, darken the text independently. On a short bar, put the entire label outside before it crosses into a different background, as can happen in ConvNeXt Fig. 2.

## Choose the fewest type roles that work

| What a reader needs to distinguish | Evidence from the [original figures](reference-cards.md#atlas-sources) | Construction |
|---|---|---|
| Stage names at a common level | MAE Fig. 1 uses Arial at 6.33 pt for four names. | One size and weight can suffice. Group by position. |
| A compact operation versus a long key | Mamba Fig. 3 uses Open Sans Condensed Bold 8.22 pt for short operations, Open Sans Regular 6.16 pt for its key and SemiBold 10.27 pt for block names. | Size the smallest critical text first. Try a real condensed face only where needed. Preserve counters and spacing. |
| Literal text versus mathematical symbols | CLIP Fig. 1 uses Helvetica for prose, Courier New for prompt fragments and Times New Roman in the matrix. | Introduce another family only when the reader must recognize a different kind of content. Follow the manuscript's [math conventions](math-typography.md). |
| A heading versus a fixed-width example | Flamingo Fig. 3 pairs a 6.67 pt bold heading with 7.33 pt regular Roboto Mono content. | Weight and whitespace can establish rank without a size increase. Check the widest line. |
| An image versus its overlaid labels | STAM Fig. 2 uses dark and light label treatments around tissue and heavy panel letters. | Target the worst local background. Use an outside label, a narrow backing or a halo that preserves nearby evidence. |

These are observed PDF sizes. Never adopt a corpus median or a source's smallest label as a target. Use [physical sizing](visual-design.md#work-in-physical-units). If the destination is unknown, try 8–9 pt for labels on an 89 mm drawing, inspect the print proof and revise. For numbers, align decimals or use tabular digits when the renderer supports them. Use consistent signs, units, precision and baselines. Compare `0 O`, `1 l I`, minus signs, superscripts, Greek and any non-Latin labels in the actual export. Match apparent letter height and stroke density when mixing scripts. Change wrapping or width before reducing type.

## Reuse and test a treatment

[Compare the nine editable variants](../assets/type-color/index.html) offline. In the synthetic example, six measurements from site A, two from B and one from C give 3.33 when observations are pooled and 5.00 when sites receive equal weight. Compare color with the font fixed, then type with color fixed. Check that A, B, C and both estimates survive grayscale. The plate uses the same geometry and 8.5–11 pt type throughout. For a real drawing, refit the layout after choosing a face.

[Type and color data](../examples/type-color.json) separates `observations` from the new `inks`, `palettes`, `faces` and `roles`. Each observation has a crop fingerprint and percentage bounds measured from the upper left. `roles` holds [points, weight]. The three colors are samples of actual PDF fills. Assigning them to A/B/C and choosing an editable fallback stack are design decisions in this example. In particular, the Flamingo treatment borrows colors from different levels of the original hierarchy. Try it when testing emphasis. The sites in this example have equal status. For additional authored options use the [color books](color-books.md).

Generate fresh masters with `python3 examples/type_color.py NEW_FOLDER`. The [renderer](../examples/type_color.py) screens text and outline contrast against each actual fill using relative sRGB luminance. The 4.5 and 3 thresholds are local warning heuristics. They cannot detect small strokes, confusing pairs, clipping or poor print reproduction. Repeat the test after any edit to the pairing. For other drawings, choose the roles the content needs and keep the selected mapping with the editable source.

In SVG use real text with an explicit font stack and the correct viewBox scale. In PowerPoint choose a single installed family per run and a suitable alternate for each script. A CSS fallback list is invalid as a PowerPoint family name. Reopen the saved master, check for font substitution in the rendered PDF when available, and recheck line breaks, equation alignment, clipping and contrast. A PDF font identifier does not establish local availability or permission to redistribute the font. Include no third-party fonts with these examples. See [render and edit checks](review-and-editing.md).
