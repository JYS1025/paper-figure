---
name: paper-figure
description: Create, revise or review publication figures for research papers, including architecture diagrams, scientific schematics, multi-panel methods, graphical abstracts and data-linked panels. Use for editable SVG or native PowerPoint figures, choosing venue-specific examples, saving and reusing palettes and typography, extracting design principles from reference figures, print-size checks and preserving manual edits. Ordinary slide decks and standalone statistical analyses are outside this skill.
license: MIT
---

# Paper figures

Design for a reader trying to reconstruct the science at the figure's printed size. Use code directly. Choose the simplest representation that explains this particular mechanism. No image draft, fixed template, palette, intermediate plan or library is required.

**Start from evidence.** Read the supplied caption, equations, code and data as needed. Identify the claim, the visual comparison that establishes it and any constraints the drawing must preserve. Resolve consequential ambiguity with the user. Keep undocumented operations out. Use measured values only from supplied evidence or reproducible computations. Identify illustrative examples.

**Design the comparison.** Decide what the reader must hold fixed and what must visibly change. Check one plausible misreading. For a nontrivial layout, use the relevant [design pattern](references/design-patterns.md) to choose between alternatives such as matched coordinates or a change of representation, crossed factors or repeated examples, shared axes or a join by ID. When asked to extract or adapt a style, [read the references](references/learn-from-figures.md) and test the transferable decision on the new content.

**Choose the editable master.** Follow the requested editor and format. Without a preference, start a new vector figure in SVG. Use actual text, named groups and editable paths. For PowerPoint, use native text, shapes, cells and attached connectors. For both, share geometry and data and verify each export. Keep photographs or scientific images independently replaceable. See [authoring](references/authoring.md) for direct SVG and dual export. Check [the host runtime](references/antigravity-environment.md) if tools are off PATH.

**Compose at final width.** Use the manuscript or venue dimensions, otherwise state a provisional width. Make the central operation visible through spatial structure. Preserve identity across panels and trace one concrete example through every branch. Simplify before shrinking. Consult [visual design](references/visual-design.md) for publication conventions, [relationships](references/relationship-review.md) for complex scope or [math](references/math-typography.md) for notation.

**Use a requested style.** For a conference, journal, paper, palette or saved preset, consult [style books](references/style-books.md). Match the exact venue and the reader's task. For a named project style, load its JSON first. Use the source as an example and prioritize the actual manuscript and submission instructions. When asked to save, keep the chosen colors, type, line treatment and role mapping in the manuscript project.

**Choose color and type together.** Assign color by meaning. Set type by role and print size. Check the longest label, smallest number and strongest fill together. Use [color and typography](references/type-and-color.md) for measured examples, fallback fonts and contrast. Preserve critical distinctions without hue.

**Review the saved file.** Run `python3 scripts/render.py FILE FRESH_DIR --pub-width-mm MM` from this skill, adding `--contract FILE.json` for independent assertions. Inspect the full render and print-width preview, check grayscale, follow the scientific relationships, correct defects and render again. [Review and editing](references/review-and-editing.md) covers alternatives and limitations. Deliver the requested masters, preview, reusable source when useful and a short note about material assumptions and checks actually run.

**Revisions** start from the latest human-edited file. Preserve unrelated work and save a new version. For review only, report findings without changing the figure. For a requested model or skill comparison, use the [evaluation protocol](references/evaluation.md).

**Optional imagery** follows [visual assets](references/visual-assets.md). Use [image drafting](references/image-first.md) if requested. Only an explicit Gemini image API request activates [that integration](references/gemini-image-api.md).

For requested imagery only, check whether this session exposes `generate_image` or the `image-generator` subagent. See [Antigravity setup](references/antigravity-environment.md).
