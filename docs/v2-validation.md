# Paper Figure 2.0 · implementation and verification

Local development on 2026-12-25, starting at `8b4d826`. The three packages come from this working tree. A GitHub installation follows the revision published on the selected branch.

The figures and counts below document the initial 2.0 evaluation. The [design study](atlas-design-study.md) covers the later reference analysis, two additional fixtures and the current packages.

## Design decisions

The updated [entry point](../skills/paper-figure/SKILL.md) routes a short brief to a suitable editor and proofing path. The model can take advantage of a specialized plotting library, write standard SVG itself or use the optional dual-export helper. Reference studies, color books and image drafting are available on demand. This design follows the emphasis on concise, task-specific guidance in [OpenAI's Astra skill guidance](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) and progressive disclosure in [Anthropic's skill authoring guidance](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices).

The skill keeps three kinds of evidence separate. Source material establishes the facts. Explicit assertions test selected relationships in the saved object tree. Rendered proofs show the appearance at a specified width. A successful structural test still needs visual inspection.

| v1 limitation | v2 behavior | Reproduction |
|---|---|---|
| A missing image service could block a new figure | Direct code is the normal route on every host | [Standalone SVG of a chirp](../skills/paper-figure/examples/chirp.mjs) uses Node built-ins. A test also removes the slide adapter before generating a graph SVG |
| Graph links were unbound strokes | Native undirected connectors use ellipse attachment sites. SVG links carry the same identities and explicit path coordinates | Move node 3 by (+9, −4) CSS px on the rebuilt gallery candidate. Exactly that node and four links changed. The maximum endpoint deviation rounded to 0.00000 px. The original gallery files remain intact |
| Missed states, multiplicity or direction | Text, fill, immediate group membership, images, repeated links, dashed links and direction can be asserted independently | [Token-selection assertions](../skills/paper-figure/examples/token-encoding.json) and [negative tests](../tests/test_editable_figures.py) |
| Print preview followed canvas pixels | Width override → contract width → declared physical width | A 672 × 360 px canvas at 88.9 mm gives a 336 × 180 px preview at 96 dpi |
| Script estimates could pass when printed text was too small | PDF measurements supplement the XML estimate | Raising only the graph test's script threshold to 6.55 pt triggered a 6.20 pt PDF warning. The example uses a 5.5 pt script threshold |
| Version-specific paths and font sizes broke example builds | Runtime discovery, size rounding before Codex layout and separate output paths | All 21 previous Codex examples rebuilt, finalized, reimported and produced previews |

## Saved examples

The [five-file report](../output/paper-examples/checks.json) includes SHA-256, renderer, counts and printed text ranges. Both distributed PPTX files passed host integrity and layout checks, single-family font validation and first-party reimport. The host approved Arial. LibreOffice's PDF used Liberation Sans variants. No desktop PowerPoint session was used.

| Example | Target | What was checked |
|---|---:|---|
| [Graph SVG](../output/paper-examples/coarsening.svg) · [PPTX](../output/paper-examples/coarsening.pptx) | 177.8 mm | 11 original and 3 pooled undirected links, 13 groups, assignment and adjacency values. The adjacency sum is 22 |
| [Tokens SVG](../output/paper-examples/token-encoding.svg) · [PPTX](../output/paper-examples/token-encoding.pptx) | 178 mm | Token positions 2, 4 and 5, 11 directed links, training-only scope, 15 formatted indices, four groups |
| [Signal SVG](../output/paper-examples/chirp.svg) | 89 mm | Analytic 6–30 Hz sweep, 250 ms Hann window, zero extension, 81 time bins, peak at 18 Hz at 0.50 s. Magnitudes are relative to the sampled maximum with a −36 dB floor |

All examples are schematic or analytic demonstrations. Each saved file passed its explicit assertions with zero review flags. Inspection covered both color and grayscale. These figures are reproducible examples, not a general model benchmark.

## Forward trial and regressions

One independent local agent used a clean copy of the portable skill with an unseen token-selection brief. It produced SVG and PPTX and identified a difference in marker scale and subscript placement after rendering. A follow-up probe measured 27 combinations of width and marker size in the local LibreOffice PDF. Thin lines used a minimum marker unit of about 2.65 CSS px. The SVG helper now approximates that renderer's triangle lengths and the adapters share native run construction. The token example was adapted from this trial. It is now a regression fixture, so exclude it from future held-out comparisons.

- **261 unit and integration tests passed** with no skips, including [22 new tests](../tests/test_editable_figures.py). They cover physical scaling, SVG portability, malformed or nonlocal references, real vector structure, revisions and cross-format failures.
- **[33 portable checks](validation/v2/portable.json)** passed on a replay of the older complex fixture, including 14 focused mathematical regions. The wider text review raised 24 flags on this historical figure, mainly small labels. The fixture was used for compatibility testing and has not been redesigned. Its regional typography result applies only to those regions.
- **[Three extracted archives](validation/v2/packages.json)** each rebuilt and rendered all five examples in a fresh directory. Each passed the skill validator, archive consistency checks and local link checks. Two consecutive package builds produced identical bytes in this environment.
- **[Historical rebuilds](validation/v2/rebuilds.json)** include the 21 examples and two gallery candidates. Transparent proxy ports still require visual review in the two gallery figures. A patch against the archived unbound graph is refused to prevent detachment.

## Reproduce

Use a local runtime with the dependencies in the [installation guide](installation.md#runtime-and-image-setup). The full check requires both slide engines, Node, Python with lxml, Pillow and pdfplumber, sharp, LibreOffice and Poppler. Set the runtime variables for the current machine. The launchers discover the standard Codex runtime and Presentations directory where available.

```sh
. ./skills/paper-figure/scripts/codex-runtime.sh
python3 scripts/sync-antigravity-port.py --check
python3 -m unittest discover -s tests -v
python3 scripts/verify-paper-packages.py --full
./run-paper-examples.sh
./run-examples.sh
./run-refined-examples.sh
./run-feedback-examples.sh
```

Omit `--full` to test SVG generators and their assertions without either PowerPoint engine or a raster renderer. To regenerate packages after a change, run `python3 scripts/sync-antigravity-port.py` followed by `python3 scripts/package-claude-skill.py --edition NAME` for each of `codex`, `claude` and `antigravity`. The shared sources are under `skills/paper-figure`. PptxGenJS and its runtime come from the Claude port. Each host retains its own environment guide.

The run used Node 24.22.3, Python 3.12.14, Artifact Tool 2.8.194, PptxGenJS 4.0.1, lxml 6.1.1, Pillow 13.0.0, pdfplumber 0.11.9, sharp 0.35.5, LibreOfficeDev 26.8.0.0.alpha0 and Poppler 26.11.0.

## Migration and limits

- Use `.svg` or `.pptx` explicitly. The helper defers editor-specific construction until export. Code that manipulated the old Codex helper's underlying live slide or presentation should use the host API directly. The helper's common shape methods, named groups and `.text.style` edits work in both adapters.
- One source can emit both formats. Manual changes to already exported files are independent. Moving an SVG element may require rerouting paths. A saved-file side check can catch detached helper links, while arbitrary imported curves, styles, text wrapping and transforms still need visual review.
- XML and PDF checks do not establish desktop application behavior. The file-level patch test moves a supported shape in the saved XML. It does not simulate dragging a group in PowerPoint. Complex math may require a dedicated equation object. A hosted Claude, Antigravity, Astra or Opus comparison was outside this local run. Use the [evaluation protocol](../skills/paper-figure/references/evaluation.md) for such a study.
