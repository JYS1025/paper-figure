# Paper Figure — Antigravity Plugin

Create and revise editable PowerPoint (`.pptx`) research figures—model architectures, methodology diagrams, process flows, and conceptual illustrations—where labels, formulas, matrix cells, shapes, and arrows stay individually editable.

## What this plugin includes

- **Skill (`skills/paper-figure`)**: Full research-figure workflow with 16 curated color books, math typography review, relationship checks, offline OOXML/XSD validation, and conservative revision patching.
- **Portable authoring engine**: Public Node.js (`PptxGenJS`) and Python (`lxml`, `Pillow`, optional `pdfplumber`) scripts with no proprietary host runtime dependencies.

## Image workflow in Antigravity

- **Default**: Uses the current session's built-in image capability when available—`generate_image` in **Antigravity CLI**, or the built-in `image-generator` subagent (`invoke_subagent`) in **Antigravity App / IDE**—to explore a full composition draft, then reconstructs explanatory elements as editable native PowerPoint objects.
- **No unsolicited API onboarding**: Uses your host account session without presenting an external provider menu or inspecting API keys. External Gemini Image API setup is loaded only if you explicitly request it.
- **Direct native authoring**: Supported whenever you ask to skip image generation or when revising an existing PPTX.

## Installation

### Antigravity CLI (`agy`)

```sh
agy plugin install /path/to/paper-figure/ports/antigravity/plugin
agy plugin list
```

### Antigravity App 2.0 / IDE

Copy this plugin directory (`plugin.json`, `assets/`, `skills/`) to:

- **User-wide**: `~/.gemini/config/plugins/paper-figure/`
- **Project-scoped**: `.agents/plugins/paper-figure/`

It activates automatically on the next turn and can be toggled from the Customizations page.

> **Workspace note**: Antigravity discovers workspace `.agents/skills/` before user plugins. If a project already has the Codex edition installed at `.agents/skills/paper-figure/`, check which entry point is loaded so Antigravity uses this portable plugin instead of the Codex runtime.

## Runtime check

From the installed `skills/paper-figure` directory:

```sh
node scripts/preflight.mjs
```

Requires Node.js 20+, Python 3.10+ (`lxml`, `Pillow`, plus `pdfplumber` for PDF math review), and a saved-PPTX renderer (such as LibreOffice + Poppler `pdftoppm`) for visual inspection. If a skill-local `.venv` exists, `runtime.mjs` detects it automatically when `FIGURE_PYTHON` is unset.
