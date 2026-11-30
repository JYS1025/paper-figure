---
name: paper-figure
description: Create or revise editable PowerPoint figures for research papers—model architectures, methodology, process and conceptual diagrams. Use when labels, modules and arrows must remain individually editable. Excludes statistical plotting and ordinary presentation decks.
license: MIT
---

# Paper figures in PowerPoint (Antigravity)

Deliver an editable `.pptx`, a preview rendered from that saved `.pptx`, and a short validation note; for draft-based creation, also include the selected full-figure visual draft. Keep text, diagram shapes, matrix/token cells and connectors native. Insert photographs, generated illustrations and pictorial icons as independent picture objects—never flatten a diagram to one image or SVG.

Before production, read [Antigravity environment and image-tool setup](references/antigravity-environment.md). This package targets Antigravity (CLI, App 2.0, and IDE) with shell execution, file output and image inspection. It does not install a custom skill into the Gemini web app. Resolve actual available tools; never invent an image-generation call. The local engine uses public PptxGenJS and Python, with no private authoring service.

## Choose the work target

- **Figure creation or revision:** create or revise the requested artifact while preserving native editability. Local edits to a saved PPTX preserve human changes and do not restart composition drafting.
- **Skill-improvement / review-only requests:** update reusable instructions/checks (do not substitute editing examples), or report observations without changing artifacts.

## Choose the image mode

For a new figure or substantial redesign, use the current session's built-in image-generation capability—the direct `generate_image` tool in Antigravity CLI or the built-in `image-generator` subagent via `invoke_subagent` in Antigravity App/IDE—for the composition draft when available, unless the user already selected another route. Follow the exposed tool or subagent schema and host authentication. No provider menu or API-key onboarding is part of this default. Read [image workflow](references/image-options.md) for failure handling and supplied images.

Generate and inspect the full composition before authoring the PPTX, following [image-first.md](references/image-first.md). Keep the actual prompt, returned image, transfer decisions and draft-to-render comparison. Record `antigravity-native` and the actual tool/subagent or provider/model information only when actually known. Native labels, formulas, shapes and connectors remain editable.

Only when the user explicitly requests use or setup of the external Gemini image API, read [the requested integration guide](references/gemini-image-api.md). Until that request, do not expose the option, offer it as a fallback, inspect credentials or run setup. A saved key, an ordinary image request, native-tool failure or exhausted quota is not that request. Reuse the explicit choice within the current task.

If the built-in image tool or subagent is absent or fails, explain the observed limitation. Continue independent preparation and discuss retrying the existing capability, using a supplied draft or direct native authoring as appropriate; do not introduce an external service. An explicit instruction to skip image generation selects direct native authoring (`no-api` in task notes). Local PPTX edits and supplied-image reconstruction need no new draft or onboarding.

## Reference routing

Read only the guides needed for the current task:

| When to read | Reference |
|---|---|
| Host setup & image routing | [antigravity-environment.md](references/antigravity-environment.md) · [image-options.md](references/image-options.md) |
| Core creation workflow | [authoring.md](references/authoring.md) · [visual-design.md](references/visual-design.md) · [color-books.md](references/color-books.md) |
| Relationships & saved-file review | [relationship-review.md](references/relationship-review.md) · [review-and-editing.md](references/review-and-editing.md) · [reference-cards.md](references/reference-cards.md) |
| Only in image-draft mode | [image-first.md](references/image-first.md) |
| Only if formulas/subscripts appear | [math-typography.md](references/math-typography.md) |
| Only if photos/icons/illustrations appear | [visual-assets.md](references/visual-assets.md) |
| Only on PPTX open/schema failures or recovery | [pptx-compatibility.md](references/pptx-compatibility.md) |
| Only if user explicitly requests Gemini API | [gemini-image-api.md](references/gemini-image-api.md) |
| Only if user requests benchmarks or blind review | [evaluation.md](references/evaluation.md) · [blind-review.md](references/blind-review.md) |

## Create

1. **Content contract & relationship plan:** Before drawing, record required labels, nodes, directed edges, hierarchy, repetition and training/inference distinctions. Add a compact private relationship plan ([relationship-review.md](references/relationship-review.md)): mark units, item vs set scope, visible endpoints, identity across views, and unknown/unspecified operations. Never invent unstated mechanisms.
2. **Scale & visual references:** Set intended paper width and aspect ratio (state a provisional width if unspecified). Inspect relevant original figures from [reference-cards.md](references/reference-cards.md) or user references to identify applicable visual devices.
3. **Representations & color roles:** Choose visual marks via [visual-design.md](references/visual-design.md). Trace the main path, branches/merges and one recurring item before styling. Select a compatible [color book](references/color-books.md) (or preserve manuscript colors) and map semantic roles to fill/stroke/accent levels explicitly.
4. **Built-in or explicitly selected image-provider mode:** Generate at least one complete composition draft with the image model ([image-first.md](references/image-first.md)). Inspect it, save the actual prompt and draft, and record transfer decisions before building.
5. **Native authoring:** Build or reconstruct every required label, formula, state mark, boundary and arrow natively using [authoring.md](references/authoring.md) and `scripts/figure.mjs` (public PptxGenJS runtime). Maintain paper-scale typography hierarchy (`publicationWidthMm` / `f.pt(...)`, bold primary titles with optional `subtitle`/rich-text runs, crisp ink contrast; see [visual-design.md](references/visual-design.md)). Create needed [visual assets](references/visual-assets.md) separately as replaceable pictures. Apply [math-typography.md](references/math-typography.md) for formulas/indices. If the host provides a PPTX skill, consult its rendering guidance without replacing this workflow. Do not recycle example compositions; independent briefs live in `examples/tasks.json`.
6. **Saved-file validation & visual review:** Run `scripts/pptx.py inspect --contract --pub-width-mm <mm>`, `scripts/pptx.py validate` (offline XSDs) and `scripts/flow_audit.py` on the **exported** PPTX; follow [pptx-compatibility.md](references/pptx-compatibility.md) on failure and resolve any small-text or flat-typography warnings. Missing/reversed required edges are semantic failures. Render at full size and intended publication width, check grayscale legibility, compare draft vs saved-PPTX render side by side when a draft was generated, and run [typography review](references/math-typography.md#review-the-saved-output) when math labels occur.
7. **Targeted repair & delivery:** Classify findings as structural defects, conditional explanation improvements or finishing changes; fix confirmed defects first while preserving successful regions (typically ≤3 rounds). Record the chosen mode; in image-draft mode link the selected draft, prompt, transfer decisions and comparison alongside final PPTX/preview (not required in no-API mode). State renderer and validation limits honestly.

## Revise a user's PPTX

Always inspect the latest saved PPTX first. Combine displayed slide position, resolved ZIP part, current ID, name, text, fingerprint and source SHA-256. Use `scripts/pptx.py patch` for conservative text replacement, single-shape/unconnected-group moves and connector styling into a **new** file ([review-and-editing.md](references/review-and-editing.md)). Use native PowerPoint for edits outside those limits—never regenerate from old scripts over human edits.

## Scope of assurance

- Simple formulas use native text with validated script formatting (not full OMML equation objects unless natively supported and validated).
- LibreOffice rendering and XSD checks do not prove desktop PowerPoint open/edit behavior; name the actual renderer tested and never claim an app edit test from XML or a preview.
- Do not re-export a human-edited PPTX through PptxGenJS or any import/export model solely to render it.
- Keep structural, visual, native-app and model-comparison results separate ([evaluation.md](references/evaluation.md), [blind-review.md](references/blind-review.md)).
