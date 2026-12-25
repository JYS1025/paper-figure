# Implementation choices

Choose the smallest authoring surface that preserves the science and the user's editing needs. These are independent entry points. Resolve script paths against this skill directory and write candidates into a new project directory. See [host setup](antigravity-environment.md) only for runtime or finalization details.

## Direct SVG

For bespoke geometry, analytical plots or dense illustrations, write SVG in the language best suited to the evidence. Use physical `width` and `height` with a proportional `viewBox`. Keep actual `text` and `tspan` elements, semantic `id` names, useful `g` groups, and editable paths with a manageable number of points. Preserve editable plot text when exporting from a plotting library. Keep vector baselines and labels separate from embedded rasters. A paper author should be able to select and change a word without editing paths.

- Make a standalone document. Embed permitted PNG, JPEG or WebP assets. Use local definitions for clips, markers and gradients. Avoid scripts, remote fonts, external files and editor-specific dependencies. Keep an editable original if a publisher also needs a derivative with outlined glyphs.
- `data-from` and `data-to` on named paths, polylines or lines are optional endpoints for machine checks. Use the IDs of visible objects, a visible stroke, and a `marker-end` for a directed edge. SVG endpoint attributes identify relationships. Moving a node in an SVG editor does not reroute geometry. Keep the source that computes the paths.
- For real data, derive marks, ordering, limits and annotations from the source. Assert a few independently known values. Keep units and normalization visible or in a caption. Follow the source analysis when it prescribes transforms, missing entries or uncertainty.
- [A standalone program](../examples/chirp.mjs) computes a signal, a time–frequency plot and a matching slice using only Node built-ins. Run `node examples/chirp.mjs OUT`. Its numerical input is analytic.
- [A tracking ablation](../examples/tracking/draw_tracking.py) joins two shuffled CSV files by variant and regime. Run `python3 examples/tracking/draw_tracking.py OUT.svg`. The [settings](../examples/tracking/variants.csv) and [observations](../examples/tracking/runs.csv) are synthetic. Keep the blank observation blank. Use `--data DIR` for compatible inputs and check labels after a change of values or names. The [fixture assertions](../examples/tracking/fixture.contract.json) apply to the original data.

## Native PowerPoint or two formats

To apply saved type, colors and strokes to either format, see [using project styles](style-books.md#save-and-apply).

The optional [Figure helper](../scripts/figure.mjs) stores geometry once. `node examples/coarsening.mjs OUT both` writes an editable SVG, PPTX candidate and matching assertions. Use `svg` or `pptx` to create only that format. [Read this example](../examples/coarsening.mjs) for nested matrix rows, curved community boundaries and attached edges. The [input](../examples/coarsening.json) specifies the expected counts. The [token example](../examples/token-encoding.mjs) shows selection in the original order and a training-only branch with [independent assertions](../examples/token-encoding.json).

For matched spatial views run `node examples/neighborhoods.mjs OUT both`. [The generator](../examples/neighborhoods.mjs) computes distances from the [synthetic coordinates](../examples/neighborhoods.json). The two panels reuse a coordinate map. One fixes radius, the other fixes count. A single scale bar serves both. Individual points remain directly editable in either file.

```js
// Save as an .mjs file. Adjust the import to the installed skill path.
import {Figure} from './scripts/figure.mjs';
const f = new Figure({width: 504, height: 144, publicationWidthMm: 88.9});
f.add('source', 'Samples', 10, 44, 134, 56, {size:f.pt(9)});
f.add('mean', 'Mean', 196, 44, 112, 56, {size:f.pt(9)});
f.label('out', [{text:'z', italic:true}, {text:'i', subscript:true}],
        380, 44, 50, 56, {size:f.pt(9.5)});
f.connect('summarize', 'source', 'mean', {width:f.pt(.75)});
f.connect('result', 'mean', 'out', {width:f.pt(.75)});
const contract = {slides:[{nodes:{source:'Samples', mean:'Mean', out:'zi'},
                           edges:[['source','mean'],['mean','out']]}]};
await f.export('work/mean.svg', {contract});
await f.export('work/mean.pptx', {contract});
```

A file name selects its real format. An existing output is protected. Both formats can share identical `.contract.json` assertions. Use a new path for each revision. One helper instance represents a single figure. For more complex work use the host's native APIs or your own SVG generator. Preserve the requested level of editability in either case. Embedding a complete SVG or PNG in a PowerPoint slide leaves the internal diagram uneditable there.

### Geometry and typography

- Coordinates, fonts, padding and line widths are CSS pixels. Use `f.pt(points)` for a size at `publicationWidthMm`. Presentation editors size the slide in physical units at 96 CSS pixels per inch. A slide placed at a smaller manuscript width scales all content. A helper SVG encodes the target millimeters directly. Keep the two aspect ratios identical.
- `f.add(id, textOrNull, x,y,w,h, options)` supports `geometry`, `fill`, `stroke`, `strokeWidth`, `dashed`, `font`, `size`, `color`, `bold`, `italic`, `align`, `valign`, `pad` and `padY`. Use six-digit RGB strings or `'none'` for no paint. Shared presets include `rect`, `roundRect`, `ellipse`, `triangle`, `diamond` and `textbox`. `f.label` defaults to transparent text. `module`, `panel`, `tokens` and `matrix` are conveniences.
- Use strings or arrays of strings and run objects with `text`, `size`, `font`, `color`, `bold`, `italic`, `subscript`, `superscript` or `breakLine`. A simple `subtitle` can use `subtitleSize` and `subtitleColor`. Choose explicit line breaks and room for text. SVG does not automatically wrap like a slide editor. `wrap:'none'` helps when comparing the two. Review [math typography](math-typography.md) for equations.
- `f.path(id, points, {fill,color,width,dashed,closed})` accepts point pairs or absolute command arrays, for example `[['M',10,80],['C',30,10,100,10,130,80],['L',10,80],['Z']]`. Use M, L, Q, C and Z. Curves become native PowerPoint freeforms. Use `path` for shapes or data traces and `connect` for attached links.
- `f.connect(id, from, to, options)` attaches to rectangles, rounded rectangles, text boxes and ellipses. Set `directed:false` for undirected edges. Options include `width`, `color`, `dashed`, `arrowLength` and `arrowWidth` (`sm`, `med`, `lg`). `behind:true` places the stroke just behind the earlier endpoint. Straight links involving circles choose ports automatically. Other links default to right → left. Override `fromSide` and `toSide` with `auto` or a cardinal side. Ellipses also support `topLeft`, `topRight`, `bottomLeft` and `bottomRight`. Use `kind:'elbow'` with facing cardinal sides or matching sides and a positive `detour` for a U-turn. Inspect routing after editing. Thin lines in LibreOffice can still have large triangles. Start with `sm` for a short link and compare the saved previews. The SVG helper approximates the observed LibreOffice marker sizes, which other editors can interpret differently.
- `f.group(id, children)` groups at least two existing objects or groups. Create inner groups first. An object has one immediate parent. The group takes its first member's layer, so group contiguous logical components and inspect overlaps. Keep nodes top-level if they will be moved with the patch tool.
- `f.image(id, bytes, x,y,w,h, {contentType,alt,fit,crop})` accepts separate PNG, JPEG and WebP assets. Use `contain` or `cover`, with optional fractional `left,top,right,bottom` crop. Reserve `stretch` for intentional resampling. See [visual assets](visual-assets.md).

## Verify the actual output

Use `python3 scripts/render.py work/mean.svg qa/svg --contract work/mean.contract.json` and the analogous command with the saved PPTX and a fresh output directory. Check the rendered result, the assertions, and the editor workflow in [review and editing](review-and-editing.md). A structural pass cannot establish scientific validity.
