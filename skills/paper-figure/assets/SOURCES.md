# Sample media

`astronaut.png`: photograph of astronaut Eileen Collins captured by NASA, supplied by scikit-image. The scikit-image data documentation identifies it as public domain.

- Documentation: https://scikit-image.org/docs/stable/api/skimage.data#skimage.data.astronaut
- Retrieved file: https://raw.githubusercontent.com/scikit-image/scikit-image/v0.20.0/skimage/data/astronaut.png
- Retrieved: 2026-09-29

Used only as an illustrative input in `02-branch`. The full scene and a cropped detail are separate picture objects. No result is claimed for this photograph. Source attribution is also in the figure and speaker notes.

## Color books

`color-books.json`, `color-books.html`, `color-books.svg`, and the individual cards in `color-books/` are original authored resources. Paper figures are linked as design references in the JSON and [color guidance](../references/color-books.md); none are embedded or redistributed in the catalog. The HEX values are curated adaptations, not extracted author palettes. RLDX-1 Figures 2 and 3 were visually inspected on 2026-09-30.

The expanded collection has 16 books, a compact `color-books-index.svg`, and four sheets in `color-books/pages/`. The ten added studies were visually inspected on 2026-09-30: BLIP-2 Fig. 1, Flamingo Fig. 3, SAM 2 Fig. 3, Mask2Former Fig. 2, RT-2 Fig. 1, DINOv2 Fig. 3, Latent Diffusion Fig. 3, DiT Fig. 3, Mamba Fig. 1, and DINO Fig. 2. Each added JSON entry records the original URL and the observed color roles. DiT's main block and Mamba's selective-state diagram were read in their original SVG renderings; the catalog does not reproduce those images.

## Design studies

The 16 editable drawings in `design-patterns/` were created for this project. [Python source](../examples/patterns.py) generates the geometry from synthetic examples. [Design patterns](../references/design-patterns.md) links each drawing to its application and the original research references. The drawings contain no paper crops or personal review data.

The three `line-styles/` diagrams share one original set encoder. [Their generator](../examples/line_styles.py) assigns selected stroke measurements to new roles. See [the comparison](../references/visual-design.md#choose-a-visual-hierarchy) for the source and limits of each mapping.

## Style books

[Style books](style-books.html) and [their data](style-books.json) link the 138 readings to reusable settings. They include 16 authored color books and 12 sets of selected vector fills from cited PDF editions. Each measured set records its source, crop fingerprint, locations and roles. New contrast pairs, type stacks, role sizes and cross-paper combinations are authored adaptations. Source papers are linked by publication URL. The ranking illustration uses four invented scores. The catalog contains no paper images, third-party fonts or personal review records. See [using the settings](../references/style-books.md).
