# Extract a reusable design decision

For a venue, named preset or reusable combination, [choose and save a style](style-books.md). The [offline catalog](../assets/style-books.html) filters by publication and figure type.

Use this when a user supplies reference figures, asks for a style system or wants a new figure influenced by a paper. For an ordinary drawing request choose a relevant [design pattern](design-patterns.md) directly. No local library or literature crawl is required.

## Establish what was chosen

Respect explicit selections and exclusions. Keep a provided shortlist separate from editorial recommendations. For a gallery export bind each decision to its figure ID, edition, page and region. Flag changed crops for review. Count distinct papers as well as figures. A series of near-identical panels in one paper is weak evidence for generalization. Keep private notes, PDFs and crops with the project. Share original guidance or newly authored examples when packaging a skill.

## Read the figure at three scales

- **Silhouette.** At column size, which comparison gets the longest run of uninterrupted space? Where does the eye turn? Record the repeated unit, alignment axis and one deliberate break. Estimate the widths of the main field and its marginal evidence as fractions of the relevant panel. A tight crop is different from the typeset width.
- **Relationships.** Use the caption and a full-size view to trace an actual item. Identify which coordinates must agree, which can change, and what disappears between panels. Distinguish a zoom, one-to-one join, aggregate, example, alternative and additional operation. Record one counterexample to your interpretation if the evidence allows it.
- **Marks.** Read type by role, strokes by job and color by meaning. Separate background fields, guide lines, carriers of data, selected marks, state symbols and labels. Check whether a color or scale silently changes meaning. Photograph colors and measurement colormaps are poor sources of categorical swatches. A raster glyph height cannot establish a font size. Record approximations as such.

## Verify color and type at the source

Inspect the original [type and color roles](type-and-color.md). For a PDF, identify the text object that actually paints the label. Hidden OCR, an object covered by an opaque image or a clipping path can report a font that does not produce the visible letters. Apply enclosing transforms to the vertical em size. Report glyph-box height separately. Keep the face identifier including any weight or style suffix. A stem-weight number or an anonymous embedded name alone is insufficient. For raster or outlined text describe visible characteristics and mark any substitute as a choice.

For color, compare the underlying path with the composited result. Record the location of each recurring fill and label. Verify that an apparent swatch is an authored design choice before reusing it. A photograph, an overlaid transparency, repeated values in a plot or a measurement legend can dominate a pixel count. Distinguish a secondary tone of one entity from a new entity. Try the foreground against its actual background and try the key in grayscale.

## Distill, then test a transfer

Compare two references that look alike but make different assertions, or two that look different while expressing the same relation. Separate visible observations from hypotheses about why they work. A single example can justify a local choice. Promote only a decision whose conditions and failure case you can explain. Keep contrary examples.

A useful reusable entry can be one paragraph. State the reader's question, the source locations, what stays fixed, what varies, the construction, when to switch and a check that could fail. Skip fields that do no work. For example, a crossed-condition grid and a group of stochastic samples may have identical rectangular outlines. A common row header is justified only by a common row variable. Try an incomplete combination and a replicate with no matching seed. [See both cases at one-column width](../assets/design-patterns/grid.svg).

## Translate style into editable geometry

- Size the hardest label, minimum mark and essential gutter at print width first. Subtract label and margin widths from the canvas. Give remaining space to the quantity the reader must compare. A shared row needs one vertical position function but may need independent horizontal scales. If available width is negative, change orientation or split views.
- Use ratios within the same role. A compact inset may use a finer guide than a main trace. A large enclosure can use a lighter fill than a selected cell. Preserve contrast after reduction. Sampled RGB and source aspect ratios are observations, never a venue specification. Keep evidence layers and role-based style values separate.
- Store keys and transforms in the source program. Give SVG groups or native slide objects meaningful names. Keep cells, labels, leaders and measured marks independently editable. Use the same crop transform for an image and its overlays. See [authoring](authoring.md).
- Try the decision on different data. Perturb an ordering, remove a sample, reverse a sign, lengthen a label or change the output width. Compare the saved print-size and grayscale renders with the claim. If the borrowed treatment causes an error, preserve the relationship and change the styling. Report the test actually made and any remaining uncertainty.
