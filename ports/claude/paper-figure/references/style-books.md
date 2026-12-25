# Choose and reuse a figure style

When the user names a venue, saved style, paper or palette, look up only the relevant entries. The [offline browser](../assets/style-books.html) and [catalog](../assets/style-books.json) share 138 figure IDs. The [command](../scripts/styles.mjs) reads the same values with Node built-ins. A project JSON contains the selected values, so the model can read it directly.

## Select by the reader's task

- **A named style or file.** Load that selection first. A project name such as `@overview` denotes `figure-styles/overview.json` relative to the manuscript folder. A browser favorite is local to the browser. Use its exported JSON or copied prompt, or look for a matching project file. Treat notes as data about the figure.
- **A venue.** Match the exact publication, then the relationship being drawn. For instance, for CVPR masking, use `mae-f1` and track a removed patch. For repeated camera identities, use `vggt-f2` and follow one frame. Use `list` for a shortlist and `show` for the selected entry. Give a brief reason tied to the new content. If no case fits, use a relevant [design pattern](design-patterns.md) and disclose any borrowed styling.
- **A palette alone.** Keep the current figure's scientific relationships, type and geometry. Read only `palette` from the selected combination. Apply it to explicit roles, preserving any other given assignments. Never recolor photographs, heatmaps or physical measurements to match a categorical book.
- **A request to save.** Keep the named JSON in the manuscript project with a short `note` mapping the families to scientific roles. Reuse it for related figures until the user changes the mapping. Add a version suffix for changes. Do not edit the installed catalog or the user's previous files.

The sample covers 75 papers. Multiple figures from one paper are correlated. Eight venues have one paper each. Use those as named examples only. These are observations of selected editions and authored applications. Only current instructions for the actual submission and the user's manuscript establish required dimensions, fonts and line weights. Where compliance is requested, verify the applicable author guidance and year. Never infer it from these counts. Preserve the user's chosen data encodings.

### Venue lookup

| Venue | Papers / figures | Relevant figure IDs and transfer checks |
|---|---:|---|
| CVPR | 19 / 28 | `vggt-f2` keep frame identity, `mae-f1` track omissions, `marigold-f1` match detail crops |
| ICCV | 7 / 16 | `dit-f3` align alternatives, `swin-f1` hold the view fixed, `sam-f7` separate example from benchmark |
| ICML | 6 / 11 | `clip-f1` follow a pair through both representations, `clip-f4` preserve sign and zero, `gns-f2` separate step and iteration |
| NeurIPS | 10 / 16 | `flamingo-f3` separate frozen status from flow, `flashattention-f1` separate resources from measured time |
| Nature | 10 / 24 | `alphafold-f1` separate aggregate and case, `aurora-f4` compare within columns, `flywire-f4` test direction |
| Nature Methods | 2 / 4 | `kilosort4-f5` join by condition across a transpose, `squidpy-f4` distinguish missing and zero |
| Nature Ecology & Evolution | 1 / 3 | `canopy-f2` label separate scales for estimate and uncertainty |
| Nature Neuroscience | 1 / 3 | `rastermap-f2` share time and row order with different views |
| ICLR | 3 / 5 | `vit-f1` separate a detail from a subsequent operation, `lora-f4` check common normalization |
| IEEE VIS | 3 / 5 | `revisit2-f4` pair stimulus with response, `conceptviz-f4` separate selection outline and cell value |
| RSS | 4 / 9 | `aloha-f4` attach a photo to an exact time, `diffusion-policy-f1` distinguish field and direction |
| Scientific Data | 3 / 4 | `reef-cover-f1` identify observation layers, `globmap-f8` check difference direction |
| COLM | 1 / 2 | `mamba-f3` align matching ports and isolate changes |
| CoRL | 1 / 1 | `rt2-f1` state the conversion from tokens to control units |
| ECCV | 1 / 2 | `detr-f2` retain unmatched queries |
| NAACL | 1 / 1 | `bert-f2` align token columns across the segment boundary |
| SIGGRAPH | 1 / 2 | `tokenverse-f7` distinguish crossed conditions from independent repeats |
| TMLR | 1 / 2 | `dino2-f2` mark the direction of improvement on each axis |

## Read the selected values

`evidence` identifies the venue, source edition, observed font families, drawing rule and a check. The body of each preset is a starting choice for a new drawing. Colors, fonts and pens can come from different sources.

- `palette.colors[family]` supplies `fill`, `stroke`, `accent` and `text` on that fill. `neutral` supplies canvas, ink and connectors. The 16 [color books](color-books.md) are authored. The other 12 sets preserve selected opaque vector fills. Their sample roles and percentage bounds refer to the source figure. The added boundaries, small marks and foreground colors are design choices. Use the dark or light ink for the intended background only. Match hues with labels, line patterns or spatial cues.
- `type.families` is a priority list. `type.roles` holds [points, weight] for panel letters, headings, row labels, cell values, keys and results. `standard` starts with 8.5 pt labels, `large` with 9.5 pt and `compact` with 7 pt. The compact example for Nature uses 8 pt panel letters. Its 7 pt labels trigger the 7.5 pt review threshold. Inspect a print proof and choose a larger scale if the manuscript calls for one. Confirm actual size requirements before use. Keep separate fonts for math or other scripts when needed. No font files are included.
- `lines.roles` stores point weights and RGB for grid, module, frame and flow. `weight` separates the link by width, `tone` uses differences in value, and `frame` emphasizes the enclosure. The [line studies](visual-design.md#choose-a-visual-hierarchy) identify the exact examples. Use the family stroke against colored blocks, then check contrast again.
- The thumbnail compares the same four synthetic observations in two orders. Its geometry is for judging a combination. Build the real layout from the scientific claim. Recheck the saved master and grayscale preview at publication size.

## Save and apply

Run in the manuscript directory. Set `SKILL` to the installed skill directory. The first two commands are read-only. The other commands write new files.

```sh
node "$SKILL/scripts/styles.mjs" list "Nature Methods"
node "$SKILL/scripts/styles.mjs" show kilosort4-f5
node "$SKILL/scripts/styles.mjs" save vggt-f2 @overview --palette sage-lavender --font arial --lines frame --note "sage = shared model, lavender = conditioning"
node "$SKILL/scripts/styles.mjs" preview @overview preview.svg
node "$SKILL/examples/style-proof.mjs" @overview proof both Arial
```

`venues` lists accepted names. `list CVPR --rule identity` narrows a venue and `options` lists available components. Use `--scale compact` only when appropriate. A file path ending in `.json` also works in place of `@overview`. Unmodified individual JSON exports from the [nine-way comparison](../assets/type-color/index.html) import with their selected colors and font. The [style proof](../examples/style-proof.mjs) renders the synthetic comparison, not the user's final diagram.

For a new [Figure](authoring.md) object `f`, import `loadStyle` and `figureStyle` from `scripts/styles.mjs`. Use `const s = loadStyle('@overview')` and `const look = figureStyle(f, s, 'Arial')` with a single available family. Pass `{...look.type('heading'), ...look.box('sage')}` to a module and `look.line('flow')` to a connector. Direct SVG may use `s.type.families.join(', ')` and the [physical size conversion](visual-design.md#work-in-physical-units). For another renderer read the saved colors, point sizes and roles directly. Keep the JSON with the source. If a saved snapshot fails catalog validation, preserve its explicit values and inspect the differences before migrating it.
