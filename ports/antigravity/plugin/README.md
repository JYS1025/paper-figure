# Paper Figure for Antigravity

Create and revise editable scientific diagrams in SVG and native PowerPoint. Start with the manuscript, equations, code or data and design for the paper's final width. Check the saved artifact with a full-size render, print-width proof and grayscale preview.

## Install and run

Use `agy plugin install /path/to/paper-figure` for the folder containing `plugin.json`, or place the full plugin in the appropriate App or IDE plugin directory. See [host setup](skills/paper-figure/references/antigravity-environment.md) for locations and dependencies. Use the [skill entry point](skills/paper-figure/SKILL.md) in an environment with local file and code tools.

From `skills/paper-figure`, use `node scripts/preflight.mjs --svg` for SVG review or `node scripts/preflight.mjs` for native PowerPoint creation. Figure authoring uses Node with PptxGenJS for PowerPoint and Python for checks. Direct SVG generation is independent of the PowerPoint library. Try `node examples/coarsening.mjs OUT both`, then check each saved file using [the review guide](skills/paper-figure/references/review-and-editing.md).

## Optional imagery

No image-model draft is required for normal work. For requested imagery, check whether `generate_image` or the `image-generator` subagent is available in this session. Keep data and annotations editable. See [image options](skills/paper-figure/references/image-options.md).
