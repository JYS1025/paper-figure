# Check and revise a saved figure

## Inspect the file that the author will receive

Run from the installed skill directory. Use a new output directory for each file and pass the actual manuscript width. Omit `--contract` if the job has no independent assertions.

```sh
python3 scripts/render.py paper.svg qa/svg --pub-width-mm 89 --contract paper.contract.json
python3 scripts/render.py paper.pptx qa/pptx --pub-width-mm 89 --contract paper.contract.json
```

The renderer checks the saved artifact and records its hash. `slide-1.png` is a detail proof. `publication-1.png` and `grayscale-1.png` use 96 pixels per inch at the requested width. A screen at unknown zoom does not establish physical size. Print or check a calibrated PDF if size is critical. `render.json` summarizes findings and `inspect.json` has the object inventory. Scale is chosen from the CLI, then the contract, then the physical document width. `--dpi` changes the detail proof.

- **SVG.** Check IDs, local references, actual text, groups, images, explicit edge metadata and simple font-size attributes. The inspector supports static, self-contained drawings and rejects active content, remote links, document types and unsupported CSS references before rendering. When helper links have side metadata, the inspector compares saved polyline ends with rectangular and elliptical ports under simple transforms. Inspect other custom routes, transforms, style rules, marker shapes, occlusions and clipped glyphs directly. If a trusted editor uses additional features, keep the master intact and verify it through that editor.
- **PPTX.** Check the inventory, [offline OOXML validation](pptx-compatibility.md), native connector geometry and a saved-file PDF render. Read `flow.json` for endpoint offsets and unresolved or transparent endpoints. Inspect `printed-text.json` for PDF fonts, measured point sizes, unusual glyph overlap and missing characters. Extraction can misread ligatures or equation order. `printedPtRange` in the XML report estimates script sizes. Actual PDF sizes can differ. The PDF check flags a glyph below the smallest allowed size on a page, allowing 0.05 pt rounding. On mixed pages, use the [math region audit](math-typography.md) for separate script and body thresholds. The PDF is a QA derivative in slide dimensions. Set placement width in the paper.
- **Limited host.** Run `python3 scripts/svg.py paper.svg` or `python3 scripts/pptx.py inspect paper.pptx` plus `python3 scripts/pptx.py validate paper.pptx` and `python3 scripts/flow_audit.py paper.pptx`. Inspect with another available renderer that reads the saved file. Report missing checks. A source preview alone does not certify export fidelity.

Look first at the print-width render without consulting the source. Describe the process and compare against the caption. Verify arrow direction, branch scope, item identity, spatial scale, units, numbers, exceptions, legends, cropped images and the smallest script. Zoom in on dense junctions, aligned labels, baselines and clipped tips. Check grayscale. For dual exports compare the same landmarks and labels side by side at equal width. Fix important errors and inspect the new file. Only claim desktop editability was tested when the file was actually opened and edited there.

## Optional assertions

Derive expected facts independently from the brief, input file or equations. Copying the generator's final object list into the assertions cannot detect omissions. A small example follows.

```json
{
  "publicationWidthMm": 89,
  "minBodyPt": 7.5,
  "minScriptPt": 5.5,
  "slides": [{
    "nodes": {"a":"Input", "b":"Output"},
    "edges": [["a","b"], {"from":"p","to":"q","directed":false,"dashed":true}],
    "groups": ["values"],
    "members": {"values":["p","q"]},
    "fills": {"selected":"#006F68"},
    "nativeOnly": false,
    "images": ["specimen"],
    "exactImages": true
  }]
}
```

Use one `slides` entry for an SVG or one per displayed slide in PowerPoint. `nodes` checks exact text by name including newlines. `groups` checks existence. `members` checks exact immediate membership, irrespective of order. `fills` checks explicit paint, not rendered appearance. Edge pairs are directed. Objects can specify `name`, `directed` and `dashed`. Multiple links between the same endpoints are counted separately. `exactEdges` and `nativeOnly` default to true. Set `exactEdges:false` for a subset. `exactImages` defaults to false. Use [the asset inventory](visual-assets.md) for mixed media. An unannotated SVG path is not an asserted edge. Native flags cannot identify every drawing flattened into outlines. Thresholds are review cues chosen for the destination.

## Preserve manual work

Read the latest saved master and change only the requested objects. Preserve unrelated content, filenames, crop choices and object naming. Write a new file. Reinspect and compare the changed and unchanged regions. Revise expected values only for intended content changes. For SVG, edit the actual named text or geometry, update related paths and check references. Keep existing IDs, viewBox, transforms, fonts and style inheritance unless they need to change.

### Local PowerPoint patch

```sh
python3 scripts/pptx.py inspect latest.pptx --output latest.json
python3 scripts/pptx.py patch latest.pptx revised.pptx --plan edit.json --receipt receipt.json
```

A plan targets current, one-based display order, resolved ZIP part, object ID, name, fingerprint and file hash. Use new paths for reports, plans and receipts. Reinspect after saving or reordering slides.

```json
{
  "sourceSha256":"<sha256 from latest.json>",
  "operations":[{
    "slide":1,"part":"ppt/slides/slide1.xml","id":"<current ID>","name":"encoder",
    "fingerprint":"<current object fingerprint>",
    "action":"replace_text","old":"Encoder","new":"Temporal encoder"
  }]
}
```

- `replace_text` changes one unambiguous substring within one run. It preserves that run's formatting. Splitting a word across styles can require the native editor.
- `move` takes `dx` and `dy` in CSS px. It supports unrotated top-level shapes and unconnected groups. Supported straight native links to rectangles, round rectangles and ellipses follow their attachment sites. Check for unrelated freeforms that visually touch the object. A legacy center-to-center graph line is not a connector. Routed, transformed or grouped connected endpoints require native rerouting.
- `style_connector` takes `widthPx` in (0, 12], `arrowWidth` and `arrowLength` in `sm`, `med` or `lg` for a directional connector.

The patch preserves untouched ZIP-entry payloads. Do not regenerate an existing user deck from stale code or round-trip it through a lossy importer. If a change exceeds the patcher's scope, use a capable native editor or describe the exact remaining manual step.
