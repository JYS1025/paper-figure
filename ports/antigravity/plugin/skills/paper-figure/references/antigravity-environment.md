# Antigravity runtime

Install the containing plugin according to your Antigravity surface:
- **Antigravity CLI (`agy`)**: run `agy plugin install /path/to/plugin`; its bundled skill is staged under `~/.gemini/antigravity-cli/plugins/paper-figure/skills/paper-figure/`. Use `agy plugin list`, or `/plugin` and `/skills` in the TUI, to inspect discovery and invoke `/paper-figure`.
- **Antigravity App 2.0 / IDE**: copy the plugin directory (`plugin.json`, `assets/`, `skills/`) to `~/.gemini/config/plugins/paper-figure/` (user-wide) or `.agents/plugins/paper-figure/` (project-scoped). It loads automatically on the next turn and can be toggled in Customizations.
- **Workspace precedence**: Antigravity reads workspace `.agents/skills/` (shared with Codex) ahead of user-level plugins. Avoid loading the Codex edition there in an Antigravity project because it requires Codex’s runtime; check the loaded entry point whenever both editions exist.
- **Legacy / enterprise Gemini CLI**: Gemini CLI does not read `plugin.json`; copy `skills/paper-figure/` directly into your Gemini CLI skills directory if needed.

Default to direct SVG or native PowerPoint code. Only for requested imagery, check `generate_image` in CLI or the `image-generator` subagent in App/IDE. See [image options](image-options.md).

## Local tools

The shared Node helper uses PptxGenJS for PowerPoint and no drawing library for SVG. Use a recent Node LTS and Python 3.10 or later. Check the available runtime using `node scripts/preflight.mjs --svg` for SVG review or `node scripts/preflight.mjs` for PowerPoint. Use `FIGURE_NODE`, `FIGURE_PYTHON` and `NODE_PATH` to select an installed runtime. Where permitted, install the included package and requirements locally in a writable copy. A package check cannot establish availability of agent tools.

Inspection needs lxml. Rendering uses Pillow with `sharp` for SVG or LibreOffice and Poppler for PowerPoint. Use `FIGURE_SOFFICE` and `FIGURE_PDFTOPPM` or the corresponding PATH commands. `FIGURE_SOFFICE_WRAPPER` takes priority when configured. PDF measurements use `pdfplumber`. If necessary, use an alternative saved-file renderer and state any missing checks.

A local portable engine test cannot establish an Antigravity host run. See [Antigravity plugins](https://www.antigravity.google/docs/plugins?tab=cli) and [Agent Skills](https://www.antigravity.google/docs/skills).
