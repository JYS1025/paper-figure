<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme/paper-figure-dark.svg">
    <img src="docs/images/readme/paper-figure.svg" width="100%" alt="Paper Figure">
  </picture>
</h1>

<p align="center">
  <strong>English</strong> · <a href="README.ko.md">한국어</a> &nbsp; | &nbsp;
  <a href="#quick-start">Quick start</a> · <a href="#examples">Examples</a> · <a href="#venue-and-project-styles">Styles</a> · <a href="output/style-showcase/samples.pdf">Print PDF</a>
</p>

**Paper Figure** helps Codex, Claude Code and Antigravity turn manuscripts, equations and data into **editable SVG and PowerPoint figures**. Specify the print width and the agent draws the figure in code, then checks the saved file at that size.

Version 2 includes [16 design patterns](skills/paper-figure/references/design-patterns.md) drawn from **138 figures across 18 conferences and journals**. Save the colors, type and line weights once and reuse them across the paper.

## Quick start

The ZIPs below match this revision. The remote install commands in the guide follow `main`. Back up local edits before extracting `paper-figure/` to your project.

| Agent | Package | Location in your manuscript project |
|---|---|---|
| Codex (GPT) | [Skill ZIP](output/paper-figure-skill.zip) | `.agents/skills/paper-figure/` |
| Claude Code | [Skill ZIP](output/paper-figure-claude-skill.zip) | `.claude/skills/paper-figure/` |
| Antigravity (Gemini) | [Plugin ZIP](output/paper-figure-antigravity-plugin.zip) | App or IDE · `.agents/plugins/paper-figure/` |

For Antigravity CLI, run `agy plugin install /path/to/paper-figure` on the extracted folder containing `plugin.json`. This repository already links the Codex and Claude Code skills for local development. In Antigravity, check that the loaded skill comes from the plugin, since `.agents/skills/paper-figure` here points to Codex.

[Installation, runtime and updates](docs/installation.md) · [Try an SVG from this checkout](#reproduce-a-figure) · [Package checks](#validation-and-current-scope)

### Ask for a figure

> Use paper-figure to draw the camera model in my manuscript at 177.8 mm. Start with CVPR preset `vggt-f2`. Keep each camera's number and color consistent from input to projection. Save the style as `@cameras`. Give me editable SVG and PowerPoint files and check both in grayscale.

For a revision, attach your latest edited master and specify what may change. Ask for a review to get findings without modifying the file.

## Examples

These three synthetic examples use published figures as design references. The diagrams, calculations and simulated data were created for this project. Each SVG and PPTX contains editable vector objects and text throughout.

**[Three-page PDF](output/style-showcase/samples.pdf)** · [Gallery ZIP with source and data](output/style-showcase.zip) · [Saved-file checks](output/style-showcase/checks.json)

Unzip the gallery and open [`index.html`](output/style-showcase/index.html) to switch between color and grayscale or preview the figures at publication width. Print the PDF at 100% for a physical size check.

### CVPR · Locating a beacon from three views

![Three orthographic views of a lighthouse, corresponding feature and score maps, and projection rays meeting at the beacon.](output/style-showcase/triangulation.png)

Follow the green camera from the second row to the lower projection plane. Two views determine the beacon's coordinates. The third checks the result. The feature and score maps are schematic.

[SVG](output/style-showcase/triangulation.svg) · [PPTX](output/style-showcase/triangulation.pptx) · [VGGT Fig. 2 style](output/style-showcase/triangulation.style.json) · [Camera coordinates](output/style-showcase/triangulation.data.json) · [Code](output/style-showcase/source/triangulation.mjs)

### NeurIPS · One gradient step in a rank-one adapter

![Frozen blue identity matrix and two trainable lilac factors, their rank-one update and four outputs before and after the step.](output/style-showcase/adapter.png)

Blue marks the frozen matrix and lilac marks the trainable factors. With a learning rate of 0.5, every output moves halfway to its target. The loss falls from 5 to 1.25.

[SVG](output/style-showcase/adapter.svg) · [PPTX](output/style-showcase/adapter.pptx) · [Flamingo Fig. 3 style](output/style-showcase/adapter.style.json) · [Matrices and gradients](output/style-showcase/adapter.data.json) · [Code](output/style-showcase/source/adapter.mjs)

### Nature · Forecast errors on curved tracks

![One simulated track, the median and interquartile range over time and paired 24-hour errors for 16 tracks.](output/style-showcase/tracks.png)

The highlighted pair in **c** identifies the track in **a**. The turn model has a smaller 24-hour error on 14 of 16 tracks. The two exceptions remain visible beside the aggregate trend.

[SVG](output/style-showcase/tracks.svg) · [PPTX](output/style-showcase/tracks.pptx) · [Aurora Fig. 4 style](output/style-showcase/tracks.style.json) · [Trajectories and errors](output/style-showcase/tracks.data.json) · [Code](output/style-showcase/source/tracks.mjs)

<details>
<summary>More examples · graphs, token selection, signals and missing data</summary>

| Example | What to follow | Editable files and source |
|---|---|---|
| Graph pooling | 11 undirected edges contribute 22 adjacency entries. Links attach to nodes in PowerPoint. | [SVG](output/paper-examples/coarsening.svg) · [PPTX](output/paper-examples/coarsening.pptx) · [Input](skills/paper-figure/examples/coarsening.json) · [Code](skills/paper-figure/examples/coarsening.mjs) |
| Token selection | Tokens 2, 4 and 5 reach the encoder. The auxiliary path runs only during training. | [SVG](output/paper-examples/token-encoding.svg) · [PPTX](output/paper-examples/token-encoding.pptx) · [Checks](skills/paper-figure/examples/token-encoding.json) · [Code](skills/paper-figure/examples/token-encoding.mjs) |
| Frequency sweep | The spectrum peaks at 18 Hz at 0.50 s in an 89 mm figure. | [SVG](output/paper-examples/chirp.svg) · [Code](skills/paper-figure/examples/chirp.mjs) |
| Spatial neighborhoods | Compare fixed radius with fixed count on the same 26 points. | [SVG](output/design-examples/neighborhoods.svg) · [PPTX](output/design-examples/neighborhoods.pptx) · [Code](skills/paper-figure/examples/neighborhoods.mjs) |
| Tracking ablation | A missing error measurement leaves the latency visible. | [SVG](output/design-examples/tracking-ablation.svg) · [Code and data](skills/paper-figure/examples/tracking) |

[Original checks](output/paper-examples/checks.json) · [Design example checks](output/design-examples/checks.json) · Earlier image-draft workflows for [masked reconstruction](output/gallery-masked-reconstruction-14) and [graph pooling](output/gallery-graph-pooling-15)

</details>

## Venue and project styles

Download the [offline style catalog](skills/paper-figure/assets/style-books.html) and open it in your browser. The catalog has a Korean interface. You can also [look up a venue and preset by ID](skills/paper-figure/references/style-books.md#venue-lookup) in English.

![Two presets rank the same four records. B moves from the second row to first place and keeps its score of five.](docs/images/readme/style-comparison.svg)

The two previews use identical records. `vggt-f2` pairs serif type with links twice as thick as the frame. `flamingo-f3` pairs monospaced type with a heavier frame. In both, you can follow **B** from the second row to first place.

1. **Choose the comparison.** Search by venue, paper or the relationship to show. The [study](docs/atlas-design-study.md) covers 75 papers, with close readings of 35 figures. Eight venues have a single paper each. Follow the current submission instructions for required dimensions and fonts.
2. **Set the visual roles.** Combine **28 palettes** (16 authored and 12 based on sampled vector fills), **11 font stacks**, three type scales and three line treatments. Keep the data colors and units intact. Font files are separate.
3. **Reuse the result.** Browser favorites stay in that browser. Export JSON or copy the prompt to your agent. A project style such as `@cameras` lives in `figure-styles/cameras.json` relative to your working directory.

To create the left preview, run these commands from the repository root with Node.js. Choose a fresh name if `@cameras` already exists.

```sh
node skills/paper-figure/scripts/styles.mjs list CVPR --rule identity
node skills/paper-figure/scripts/styles.mjs save vggt-f2 @cameras \
  --note "Camera 1 = apricot, 2 = leaf, 3 = sky"
node skills/paper-figure/scripts/styles.mjs preview @cameras cameras.svg
```

> Use `@cameras` for the appendix. Keep the existing camera IDs, photographs and axis limits.

[Style data](skills/paper-figure/assets/style-books.json) · [Save and apply](skills/paper-figure/references/style-books.md#save-and-apply) · [Compare type and color offline](skills/paper-figure/assets/type-color/index.html) · [Study a new reference](skills/paper-figure/references/learn-from-figures.md)

<details>
<summary>Preview the 16 authored palettes</summary>

![Sixteen palettes with fill, stroke and accent levels.](skills/paper-figure/assets/color-books-index.svg)

[Selection guide](skills/paper-figure/references/color-books.md) · [Palette data](skills/paper-figure/assets/color-books.json) · [Individual cards](skills/paper-figure/assets/color-books) · [Typography guide](skills/paper-figure/references/type-and-color.md)

</details>

## Reproduce a figure

Run this command from the root of the full repository with a fresh output directory. The lighthouse example uses only Node.js to generate SVG.

```sh
node output/style-showcase/source/triangulation.mjs figure-demo svg
```

The directory contains the SVG, camera data, style JSON and checks for the expected labels, groups and fills. To generate both formats, change `svg` to `both` and use another output directory. Codex uses its host's Artifact Tool and Presentations runtime. Claude Code and Antigravity use PptxGenJS and Python.

To render the saved SVG at the specified width and check its contents, install the [review dependencies](docs/installation.md#runtime-and-image-setup), then run the following from the repository root.

```sh
python3 skills/paper-figure/scripts/render.py \
  figure-demo/triangulation.svg figure-demo/proof \
  --contract figure-demo/triangulation.contract.json
```

In Codex, see the [runtime setup](skills/paper-figure/references/codex-environment.md) if the tools are outside your shell's search path. The [example runner](run-paper-examples.sh) builds the earlier set of eight files.

## Validation and current scope

- **Editing.** SVG is the default for a new vector figure. SVG paths need repositioning when you move a node. The PowerPoint helper supports attached connectors. Changes made in one exported file do not propagate to the other.
- **Rendering.** All 169 text labels match between the SVG and PPTX files in the [three examples](output/style-showcase/checks.json). Neither format embeds bitmaps in these examples. LibreOffice rendered the PPTX files with Liberation substitute fonts for the PDF. Check the final type in your editor.
- **Coverage.** The [package checks](docs/validation/atlas-packages.json) exercise all three editions locally. Desktop PowerPoint editing and independent runs by hosted models require separate evaluation. See the [validation record](docs/v2-validation.md).

## Documentation

| Topic | Resources |
|---|---|
| Skill entry points | [Codex](skills/paper-figure/SKILL.md) · [Claude Code](ports/claude/paper-figure/SKILL.md) · [Antigravity](ports/antigravity/plugin/skills/paper-figure/SKILL.md) |
| Runtime | [Codex](skills/paper-figure/references/authoring.md) · [Claude Code](ports/claude/paper-figure/references/claude-environment.md) · [Antigravity](ports/antigravity/plugin/skills/paper-figure/references/antigravity-environment.md) |
| Reference analysis | [Figure Atlas](scripts/figure_atlas/README.md) · [Design study](docs/atlas-design-study.md) (Korean) · [Source for 16 examples](skills/paper-figure/examples/patterns.py) |
| Drawing | [Notation](skills/paper-figure/references/math-typography.md) · [Scientific relationships](skills/paper-figure/references/relationship-review.md) · [Visual assets](skills/paper-figure/references/visual-assets.md) · [Optional image drafts](skills/paper-figure/references/image-first.md) |
| Revision and testing | [Preserve existing edits](skills/paper-figure/references/review-and-editing.md) · [Evaluation protocol](skills/paper-figure/references/evaluation.md) · [Blind review](skills/paper-figure/references/blind-review.md) |

## Contributing

Report the agent, edition, expected result and a minimal reproducible example with a saved-file preview. Edit shared logic in `skills/paper-figure/` and the portable PowerPoint adapter in `ports/claude/paper-figure/`. Run `python3 scripts/sync-antigravity-port.py` to update both ports, then repeat with `--check`. To rebuild the banner and style comparison, run `python3 scripts/build-readme-assets.py` with Node.js on your path.

## License and attribution

[MIT](LICENSE) with [third-party schema notices](skills/paper-figure/assets/ooxml-xsd/NOTICE.txt). See [asset credits](skills/paper-figure/assets/SOURCES.md) and [paper references](skills/paper-figure/references/reference-cards.md). Original paper PDFs and crops stay outside the distributed catalog.

---

<p align="center">
  <a href="https://github.com/JYS1025/paper-figure/stargazers"><img src="docs/images/readme/badge-stars.svg" alt="GitHub stars" height="20"/></a>
  <a href="https://github.com/JYS1025/paper-figure/forks"><img src="docs/images/readme/badge-forks.svg" alt="GitHub forks" height="20"/></a>
  <a href="https://github.com/JYS1025/paper-figure/watchers"><img src="docs/images/readme/badge-watchers.svg" alt="GitHub watchers" height="20"/></a>
  <a href="docs/repository-badges.md"><img src="docs/images/readme/badge-views.svg" alt="GitHub page views in the 14 days preceding the date shown" height="20"/></a>
</p>

<p align="center"><a href="docs/repository-badges.md">About these counters</a> · <a href="#quick-start">Quick start</a></p>
