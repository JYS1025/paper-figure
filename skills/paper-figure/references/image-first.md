# Optional composition draft

Use this route when the user requests an image-model draft, a reference-based comparison or a pictorial exploration. An editable SVG or PPTX can be designed directly in code. Generating an illustration for one region is independent of drafting the composition.

1. Identify which question the draft should answer, such as viewing angle, visual hierarchy, relative scale or a difficult assembly. Preserve manuscript facts separately. Use only material suitable for the selected service.
2. For a requested image-model draft use an available authorized host tool or the user's selected provider. Do not silently switch providers. If a specified tool is unavailable, explain the gap and complete the independent work that remains possible. Only an explicit request for the external [Gemini image API](gemini-image-api.md) activates its setup or calls.
3. Inspect the real draft. Keep useful spatial decisions and correct invented detail, garbled notation, false edges or unsupported measurements. Retain the draft and actual prompt when the user needs the design history. Do not present a code render as a generated image-model draft.
4. Build the editable master using [authoring](authoring.md). Use [separate assets](visual-assets.md) only where appropriate. Compare the saved render and selected draft at the same width. Prioritize the source science, readable labels and the requested editing behavior.

For an exact reconstruction based on supplied artwork, preserve intentional style and mark any inferred geometry or unreadable labels. A raster reference can guide reconstruction but cannot establish information not visible in the source.
