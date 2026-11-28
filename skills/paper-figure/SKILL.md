---
name: paper-figure
description: Create or revise editable PowerPoint figures for research papers—model architectures, methodology, process and conceptual diagrams. Use when labels, modules and arrows must remain individually editable. Excludes statistical plotting and ordinary presentation decks.
license: MIT
---

# Paper figures in PowerPoint

Deliver an editable `.pptx`, a preview rendered from that saved `.pptx`, and a short validation note; for draft-based creation, also include the selected full-figure visual draft. Keep text, diagram shapes, matrix/token cells and connectors native. Insert photographs, generated illustrations and pictorial icons as independent picture objects—never flatten a diagram to one image or SVG.

## Choose the work target

- **New figure or substantial redesign:** generate and inspect a full-figure image-model draft **before** authoring the PPTX, then rebuild its useful visual composition with editable native objects and verify the saved file. Read [image-first.md](references/image-first.md) first. Icon-only generation, code sketches, or post-hoc images do not satisfy this stage. If the host image tool is unavailable, report the blocker rather than silently substituting direct authoring.
- **Revision to an existing PPTX:** preserve local human edits on the latest saved file; do not restart composition drafting.
- **Explicit route exception:** honor a user instruction to skip drafting or reproduce a supplied raster exactly, and record that route explicitly.
- **Skill-improvement / review-only requests:** update reusable instructions/checks (do not substitute editing examples), or report observations without changing artifacts.

## Image provider

Use the available host image-generation tool by default. Never surface external API choices, registration or credential checks during ordinary work or as a fallback after native-tool failure. Only when the user explicitly requests use or setup of the Gemini image API, read [gemini-image-api.md](references/gemini-image-api.md) and run `scripts/gemini_image.py` with the configured Python runtime. A saved key, generic image request or mentioning Gemini as a host does not select this provider.

## Reference routing

Read only the guides needed for the current task:

| When to read | Reference |
|---|---|
| Core creation workflow | [image-first.md](references/image-first.md) · [authoring.md](references/authoring.md) · [visual-design.md](references/visual-design.md) · [color-books.md](references/color-books.md) |
| Relationships & saved-file review | [relationship-review.md](references/relationship-review.md) · [review-and-editing.md](references/review-and-editing.md) · [reference-cards.md](references/reference-cards.md) |
| Only if formulas/subscripts appear | [math-typography.md](references/math-typography.md) |
| Only if photos/icons/illustrations appear | [visual-assets.md](references/visual-assets.md) |
| Only on PPTX open/schema failures or recovery | [pptx-compatibility.md](references/pptx-compatibility.md) |
| Only if user explicitly requests Gemini API | [gemini-image-api.md](references/gemini-image-api.md) |
| Only if user requests benchmarks or blind review | [evaluation.md](references/evaluation.md) · [blind-review.md](references/blind-review.md) |

## Create

1. **Content contract & relationship plan:** Before drawing, record required labels, nodes, directed edges, hierarchy, repetition and training/inference distinctions. Add a compact private relationship plan ([relationship-review.md](references/relationship-review.md)): mark units, item vs set scope, visible endpoints, identity across views, and unknown/unspecified operations. Never invent unstated mechanisms.
2. **Scale & visual references:** Set intended paper width and aspect ratio (state a provisional width if unspecified). Inspect relevant original figures from [reference-cards.md](references/reference-cards.md) or user references to identify applicable visual devices.
3. **Representations & color roles:** Choose visual marks via [visual-design.md](references/visual-design.md). Trace the main path, branches/merges and one recurring item before styling. Select a compatible [color book](references/color-books.md) (or preserve manuscript colors) and map semantic roles to fill/stroke/accent levels explicitly.
4. **Full-figure draft:** Generate at least one complete composition draft with the image model ([image-first.md](references/image-first.md)). Inspect it, save the actual prompt and draft, and record transfer decisions (what layout/hierarchy to preserve, what semantic mistakes to correct) before building.
5. **Native reconstruction:** Rebuild every required label, formula, state mark, boundary and arrow natively using [authoring.md](references/authoring.md) and `scripts/figure.mjs` (bundled Artifact Tool runtime). Maintain paper-scale typography hierarchy (`publicationWidthMm` / `f.pt(...)`, bold primary titles vs regular annotations, crisp ink contrast; see [visual-design.md](references/visual-design.md)). Create needed [visual assets](references/visual-assets.md) separately as replaceable pictures. Apply [math-typography.md](references/math-typography.md) for formulas/indices and follow the host Presentations finalization instructions. Do not recycle example compositions; independent briefs live in `examples/tasks.json`.
6. **Saved-file validation & visual review:** Run `scripts/pptx.py inspect --contract --pub-width-mm <mm>`, `scripts/pptx.py validate` (offline XSDs) and `scripts/flow_audit.py` on the **exported** PPTX; follow [pptx-compatibility.md](references/pptx-compatibility.md) on failure and resolve any small-text or flat-typography warnings. Missing/reversed required edges are semantic failures. Render at full size and intended publication width, check grayscale legibility, compare draft vs saved-PPTX render side by side at equal width, and run [typography review](references/math-typography.md#review-the-saved-output) when math labels occur.
7. **Targeted repair & delivery:** Classify findings as structural defects, conditional explanation improvements or finishing changes; fix confirmed defects first while preserving successful regions (typically ≤3 rounds). Confirm draft, prompt, transfer decisions and draft-to-render comparison are recorded, link the selected draft alongside final PPTX/preview, and state any route exception or renderer limitation honestly.

## Revise a user's PPTX

Always inspect the latest saved PPTX first. Combine displayed slide position, resolved ZIP part, current ID, name, text, fingerprint and source SHA-256. Use `scripts/pptx.py patch` for conservative text replacement, single-shape/unconnected-group moves and connector styling into a **new** file ([review-and-editing.md](references/review-and-editing.md)). Use native PowerPoint for edits outside those limits—never regenerate from old scripts over human edits.

## Scope of assurance

- Simple formulas use native text with validated script formatting (not full OMML equation objects unless natively supported and validated).
- LibreOffice rendering and XSD checks do not prove desktop PowerPoint open/edit behavior; name the actual renderer tested and never claim an app edit test from XML or a preview.
- Do not re-export a human-edited PPTX through Artifact Tool solely to render it.
- Keep structural, visual, native-app and model-comparison results separate ([evaluation.md](references/evaluation.md), [blind-review.md](references/blind-review.md)).
