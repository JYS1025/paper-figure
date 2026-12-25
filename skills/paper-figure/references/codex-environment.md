# Codex runtime

Use the host's selected environment. In a POSIX shell with local Codex dependencies installed outside PATH, source the included resolver from this skill folder before other commands in the same shell.

```sh
. ./scripts/codex-runtime.sh
node examples/chirp.mjs /path/to/new-work
python3 scripts/render.py /path/to/new-work/chirp.svg /path/to/new-qa
```

The resolver respects explicit overrides and looks under `TASK_RUNTIME` or the standard Codex dependency directory. It does not install anything. If a managed host provides a different interpreter, use its specified executable.

For SVG, direct authoring and `Figure.svg()` need no presentation library. The helper uses Node built-ins. Inspection uses Python with lxml. `render.py` also uses Pillow and Node with `sharp` for SVG. Set `NODE_PATH` to the actual Node module directory before launching Python. Use `FIGURE_NODE` and `FIGURE_PYTHON` if the selected executables differ from those on PATH. A crop in the helper needs Pillow to read the original pixel size.

For a new PowerPoint, follow the installed Presentations skill's active authoring and finalization instructions. Use the host's bundled `@oai/artifact-tool`, the configured Python runtime and a separate staging directory for candidates. Resolve the host runtime from the available workspace dependencies. If necessary set `ARTIFACT_NODE_MODULES` to that Node module directory. For new designs use one approved family across labels and notation as required by the current host validator, pass the custom figure canvas size, and select whole or half-point slide text sizes before placement. The adapter rounds to the nearest half point at slide scale. Check effective sizes after placement.

The helper exports a candidate. Follow the active host's finalization requirements before delivery. See the end of [the example builder](../examples/build-examples.mjs) for the installed host adapter pattern. Rerun saved-file checks on the final copy. The example builder's dimensions and family list belong to its own fixture.

`render.py` can use `FIGURE_SOFFICE` and `FIGURE_PDFTOPPM` for LibreOffice and Poppler, or the matching command-line flags. `pdfplumber` enables PDF measurements. Use a different verified saved-file renderer if necessary. Keep the master, proofs and any diagnostic receipts separate. Never install packages or call image services merely to start an SVG.
