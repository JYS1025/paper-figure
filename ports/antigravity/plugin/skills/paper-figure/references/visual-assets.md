# Scientific images and illustrative assets

Draw the explanation directly. Use a separate picture when the image itself conveys information, such as a specimen, acquired scan, instrument photograph or a user-requested illustration. Prefer the supplied original, preserve its aspect ratio, note the source and reuse permission where relevant, and follow the venue's image-integrity rules. Keep figure lettering, pointers, boundaries, legends and scale bars independent.

## Evidence

- Preserve source data. Never generate, extend, heal, invent or silently replace a measured result. Annotate on a separate layer. Make crops, contrast adjustments, compositing, resampling and channel choices reproducible. Mark joins and insets. Use the same valid transformation across comparable samples.
- Derive scale bars from calibration and the crop actually shown. For a 20 µm bar at 0.5 µm per source pixel, show 40 source pixels multiplied by the displayed crop scale. If calibration is absent, request it if essential or leave the scale unspecified.
- For a label-free illustration or pictorial icon, use an available approved tool when needed. Keep synthetic material visibly distinct from observations and disclose it. Use [composition drafting](image-first.md) for explicitly requested image drafts. Follow the user's provider choice and applicable host rules. Only an explicit request for the [Gemini image API](gemini-image-api.md) warrants setup or a call to that service.

## Authoring and checks

```js
f.image('specimen', bytes, 20, 32, 240, 160, {
  alt:'Source specimen, central crop', contentType:'image/png', fit:'contain',
  crop:{left:.1, top:.05, right:.1, bottom:.05}
});
```

`contain` preserves the whole selected crop and may leave margins. `cover` can remove additional content. In a comparative grid, compare actual physical scales after fitting. Compute effective ppi as retained source pixels divided by placed inches. Increasing the preview density cannot restore missing source resolution.

In SVG use local embedded images with meaningful IDs. In PowerPoint keep each picture replaceable. Byte-identical pictures may share media bytes while remaining separate objects. For a mixed-media contract set `nativeOnly:false`, list the exact picture names in `images` and set `exactImages:true` when the list is complete. Inspect each crop, its relationship to overlays and any accidental duplicates on the saved artifact. A list of pictures alone cannot prove correct provenance.
