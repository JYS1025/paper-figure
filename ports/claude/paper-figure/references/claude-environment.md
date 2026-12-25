# Claude runtime

Choose the actual authoring and rendering capabilities available in this session. Direct SVG works without a PowerPoint engine or image service. The helper needs Node.js for drawing. A new PPTX uses PptxGenJS and Python with lxml and Pillow. For an existing user PPTX use [local editing](review-and-editing.md). Use the host's required file-delivery and review procedures.

From the skill directory, `node scripts/preflight.mjs --svg` checks the included SVG review path. `node scripts/preflight.mjs` checks portable PowerPoint authoring. Neither selects an image provider. For [optional requested images](image-options.md), check the actual host tools separately.

`FIGURE_PYTHON` selects Python. If unset, the helper looks for a skill-local `.venv`, then `python3`. Set `FIGURE_NODE` or `NODE_PATH` to the actual runtime if required. Prefer local packages already available. Where installation is allowed, use a writable copy with a recent Node LTS and Python 3.10 or later.

```sh
npm install --omit=dev
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
node scripts/preflight.mjs
```

The static SVG inspector needs lxml. The supplied SVG renderer uses Pillow and the optional `sharp` package. The PowerPoint renderer uses LibreOffice and Poppler on PATH or `FIGURE_SOFFICE` and `FIGURE_PDFTOPPM`. For a host-supplied Python wrapper use `FIGURE_SOFFICE_WRAPPER`. The wrapper takes priority. `pdfplumber` enables PDF text checks. Inspect actual font substitutions. Use another available saved-file renderer if necessary and state any gaps.

Some hosts restrict network or local execution. Use available tools to complete independent work. Do not promise execution inside a particular Claude container from a local build. See [Claude Code skills](https://code.claude.com/docs/en/skills) and [Agent Skills environments](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview).
