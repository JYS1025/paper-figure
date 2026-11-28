---
name: paper-figure
description: Create or revise editable PowerPoint figures for research papers—model architectures, methodology, process and conceptual diagrams. Use when labels, modules and arrows must remain individually editable. Excludes statistical plotting and ordinary presentation decks.
license: MIT
---

# Paper figures in PowerPoint (Claude)

Deliver an editable `.pptx`, a preview rendered from that saved `.pptx`, and a short validation note; for draft-based creation, also include the selected full-figure visual draft. Keep text, diagram shapes, matrix/token cells and connectors native. Insert photographs, generated illustrations and pictorial icons as independent picture objects—never flatten a diagram to one image or SVG.

Before production, read [Claude environment and image-tool setup](references/claude-environment.md). This package works with Claude Code and Claude environments that expose code execution and file output. Resolve actual available tools; never invent an image-generation call. The local engine uses public PptxGenJS and Python, with no private authoring service.

## Choose the work target

- **Figure creation or revision:** create or revise the requested artifact while preserving native editability. Local edits to a saved PPTX preserve human changes and do not restart composition drafting.
- **Skill-improvement / review-only requests:** update reusable instructions/checks (do not substitute editing examples), or report observations without changing artifacts.

## Choose the image mode

Use direct native authoring by default: preserve reference review, color roles, scientific relationships and saved-file validation without claiming an image-model draft. Do not present an API/no-API menu or request key registration. Read [image workflow](references/image-options.md) for supplied images and previously selected providers.

Only after an explicit user request to use or configure the external Gemini image API, read [the requested integration guide](references/gemini-image-api.md) and use its bundled client. Until then, do not suggest that integration, inspect credentials or start setup, including after an image-tool failure. A stored key and a generic image-generation request are not explicit provider choices. Reuse the user's explicit choice within the current task.

In a selected image-generation route, complete the [image-first workflow](references/image-first.md) before PPTX authoring and retain the actual prompt, image and transfer decisions. Local PPTX edits and supplied-image reconstruction do not restart drafting or onboarding.

## Reference routing

Read only the guides needed for the current task:

| When to read | Reference |
|---|---|
| Host setup & image routing | [claude-environment.md](references/claude-environment.md) · [image-options.md](references/image-options.md) |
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
4. **Explicitly selected image-provider mode only:** Generate at least one complete composition draft with the image model ([image-first.md](references/image-first.md)). Inspect it, save the actual prompt and draft, and record transfer decisions before building.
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
