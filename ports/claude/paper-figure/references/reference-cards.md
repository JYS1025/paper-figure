# Reference cards

These are our interpretations of published figures. They are not rules endorsed by the paper authors. Use the original for visual study; generate original native elements for the user's content. No source images are redistributed with this skill.

Use the [design patterns](design-patterns.md) to decide which relationships to carry over. See [learning from references](learn-from-figures.md) to study additional examples.

## State changes: MAE

- Original: [MAE architecture](https://arxiv.org/html/2111.06377v3/arch.png).
- Meaning: visible/masked patch states and the transformations from input through representation to reconstruction.
- Layout principle: show where missing positions are suppressed and where they return. Preserve source identity through packing and restoration. The example need not imply a specific mask ratio.
- Color/shape: colors distinguish token state; varying module scale can distinguish their roles. Decorative color cycling would destroy that meaning.
- Suitable: masking, selection, compression, reconstruction, staged transformations.
- Misuse: coloring unrelated modules like patch states, implying a state change that the method does not have, or copying original module proportions when they are irrelevant.
- Native elements: `tokens()` with a named group and separately editable cells; rectangular modules. See `06-tokens`.

## Semantic consistency across panels: CLIP

- Original: [CLIP diagrams](https://arxiv.org/html/2103.00020v1/main-diagrams.png).
- Meaning: image and text branches and their pairwise correspondence.
- Layout principle: separate views of a method into readable panels while keeping roles consistent; label matrix axes and the reading order.
- Color/shape: modality color remains stable across panels; the matrix highlights correspondence rather than embellishment.
- Suitable: paired inputs, matching, contrastive objectives, training/application views.
- Misuse: reusing the same color for a different role in the next panel; dropping negative pairs or objective details that are essential to the supplied method.
- Native elements: `panel()`, `matrix()`, labeled modules. See `05-panels`.

## Relationships expressed spatially: U-Net

- Original: [U-Net architecture](https://lmbweb.informatik.uni-freiburg.de/people/ronneber/u-net/u-net-architecture.png).
- Meaning: encoder/decoder symmetry, resolution changes and matching skip levels.
- Layout principle: pair related levels and align skip endpoints. Reserve a lane for each connection; module size can encode scale if explicitly labeled.
- Color/shape: consistent operation roles; shape size expresses a quantity only when the reader is told what it means.
- Suitable: multiscale encoders, decoders, hierarchical processing, paired routes.
- Misuse: symmetric layout suggesting a nonexistent symmetry; blindly reproducing tiny original numeric labels at an unreadable publication size.
- Native elements: rectangles of chosen sizes, connectors with selected sides, level annotations. See `04-skip`.

## Hierarchy and repetition: Transformer

- Original: [Transformer architecture](https://arxiv.org/html/1706.03762v7/Figures/ModalNet-21.png).
- Meaning: nested modules, repetition and residual pathways.
- Layout principle: one readable representative block plus a repeat count; separate main path from bypass lanes. Enclosure means containment, not automatically shared weights.
- Color/shape: operation colors remain consistent; connector style differentiates role when a legend or label makes the meaning clear.
- Suitable: repeated blocks, nested submodules, residual or conditioning paths.
- Misuse: turning repetition into a feedback loop; implying weight sharing merely by drawing one block; connecting a bypass to the wrong addition.
- Native elements: `panel()` with repeat label, `group()` for objects edited together, native connected arrows. See `03-repeat`.

## Related color strengths: RLDX-1

- Original: [Figure 2 overview](https://arxiv.org/html/2605.03269v2/fig2_overview_rldx.png), [Figure 3 architecture](https://arxiv.org/html/2605.03269v2/fig3_overview_architecture.png), visually inspected 2026-09-30.
- Meaning: nested model structure, recurring token families and supporting motion/memory modules.
- Color/shape: pale mint enclosures, lavender supporting regions, stronger teal blocks and purple/mint/blue tokens. Figure 2 gives all three stream modules the same lavender, grouping their structural role.
- Suitable: maintaining a related palette across a broad overview and a denser detail view.
- Misuse: giving every modality a new hue automatically; importing the memory/stream structure into a method without it; claiming that the adapted HEX values are author-specified.
- Reuse: [color books](color-books.md), especially `sage-lavender`, provide original palette values and application guidance rather than a copied diagram.

## Icon role and mathematical typography

The following originals were visually inspected on 2026-09-30. They are selected examples, not a survey of how often a style occurs across publications.

- [BLIP-2, Figures 1–2](https://arxiv.org/html/2301.12597v3): small flat snowflakes mark frozen modules while photographs supply image content. The state symbol and the observed scene have different visual roles.
- [Flamingo, Figure 3](https://arxiv.org/html/2204.14198v2): repeated snowflakes and a legend identify frozen modules; photographic inputs remain concrete examples. A status pictogram need not become a detailed object illustration.
- [RLDX-1, Figures 2–3](https://arxiv.org/html/2605.03269v2): video frames supply observations; tokens, blocks and operation marks express internal structure. This reference does not imply that hardware icons are required.
- [CLIP, Figure 1](https://arxiv.org/html/2103.00020v1/main-diagrams.png): photographs, text examples and indexed correspondence entries serve distinct roles. Its small indices form a consistent notation system; matching the font style alone is not enough.
- [DiT, Figure 3](https://arxiv.org/html/2212.09748v2#S1.F3): ordinary module labels are distinct from the mathematical alpha/gamma/beta labels and their indices. Compare mathematical roles, script proportions and spacing, not just font family.

Apply these observations through [visual assets](visual-assets.md) and [mathematical typography](math-typography.md). Do not infer a mandatory serif font, pictogram quota or ban on richer scientific illustrations.

## Choosing instead of copying

Start from the content contract. Choose a reading path and one primary emphasis. Mix useful principles when the content needs it. A linear pipeline with no state information does not benefit from adding tokens merely to resemble MAE. A matrix is not required for every two-branch method. The reference cards guide judgment; they do not define four fixed templates.

## Direct visual observations from the revision review

The original images were opened and inspected on 2026-09-29. MAE shows photographic patches as well as abstract tokens; CLIP combines example media, text, embeddings and a fully indexed matrix. U-Net encodes spatial scale in feature-map geometry, while the Transformer gets detail from internal operations and exact joins. These differences were missing from the first all-box examples.

The Codex edition includes `examples/build-rich-examples.mjs` with revised demonstrations of 02 photograph/crop with native region marks, 04 scaled feature planes, 05 concrete paired patterns and a correspondence matrix, 06 stable token identities and weighted vectors, 07 irregular samples and aligned support. The original builder is a structural baseline, not a target for publication quality. See [visual design](visual-design.md) for representation choices and honest illustrative-data handling.

## Atlas sources

The following source pages support the decisions in [Design patterns](design-patterns.md). Each link points to the PDF edition studied. Publication and preprint pagination can differ. The examples are optional when using the skill offline.

| Pattern | Reference figures |
|---|---|
| [Identity](design-patterns.md#identity) | [VGGT Fig. 2](https://openaccess.thecvf.com/content/CVPR2025/papers/Wang_VGGT_Visual_Geometry_Grounded_Transformer_CVPR_2025_paper.pdf#page=3) · [MAE Fig. 1](https://openaccess.thecvf.com/content/CVPR2022/papers/He_Masked_Autoencoders_Are_Scalable_Vision_Learners_CVPR_2022_paper.pdf#page=1) |
| [Expand](design-patterns.md#expand) | [ViT Fig. 1](https://arxiv.org/pdf/2010.11929v2#page=3) · [Graph Network Simulator Fig. 2](https://proceedings.mlr.press/v119/sanchez-gonzalez20a/sanchez-gonzalez20a.pdf#page=2) · [Whisper Fig. 1](https://proceedings.mlr.press/v202/radford23a/radford23a.pdf#page=3) |
| [Variant](design-patterns.md#variant) | [DiT Fig. 3](https://openaccess.thecvf.com/content/ICCV2023/papers/Peebles_Scalable_Diffusion_Models_with_Transformers_ICCV_2023_paper.pdf#page=3) · [Mamba Fig. 3](https://arxiv.org/pdf/2312.00752v2#page=8) |
| [Scope](design-patterns.md#scope) | [Flamingo Fig. 3](https://proceedings.neurips.cc/paper_files/paper/2022/file/960a172bc7fbf0177ccccbb411a7d800-Paper-Conference.pdf#page=4) · [Dreamer Fig. 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC12003158.1/PMC12003158.1.pdf#page=2) · [AlphaTensor Fig. 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC9534758.1/PMC9534758.1.pdf#page=3) |
| [Translate](design-patterns.md#translate) | [pixelSplat Fig. 3](https://openaccess.thecvf.com/content/CVPR2024/papers/Charatan_pixelSplat_3D_Gaussian_Splats_from_Image_Pairs_for_Scalable_Generalizable_CVPR_2024_paper.pdf#page=4) · [D4RT Fig. 1](https://openaccess.thecvf.com/content/CVPR2026/papers/Zhang_Efficiently_Reconstructing_Dynamic_Scenes_One_D4RT_at_a_Time_CVPR_2026_paper.pdf#page=1) · [CLIP Fig. 1](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=2) |
| [Geometry](design-patterns.md#geometry) | [Swin Transformer Fig. 1](https://openaccess.thecvf.com/content/ICCV2021/papers/Liu_Swin_Transformer_Hierarchical_Vision_Transformer_Using_Shifted_Windows_ICCV_2021_paper.pdf#page=1) · [Mip-NeRF Fig. 1](https://openaccess.thecvf.com/content/ICCV2021/papers/Barron_Mip-NeRF_A_Multiscale_Representation_for_Anti-Aliasing_Neural_Radiance_Fields_ICCV_2021_paper.pdf#page=1) · [Diffusion Policy Fig. 1](https://www.roboticsproceedings.org/rss19/p026.pdf#page=1) |
| [Planes](design-patterns.md#planes) | [Reef Cover Fig. 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC8329285.1/PMC8329285.1.pdf#page=2) · [STAM Fig. 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12422980.1/PMC12422980.1.pdf#page=3) |
| [Detail](design-patterns.md#detail) | [Marigold Fig. 1](https://openaccess.thecvf.com/content/CVPR2024/papers/Ke_Repurposing_Diffusion-Based_Image_Generators_for_Monocular_Depth_Estimation_CVPR_2024_paper.pdf#page=1) · [Humans in 4D Fig. 1](https://openaccess.thecvf.com/content/ICCV2023/papers/Goel_Humans_in_4D_Reconstructing_and_Tracking_Humans_with_Transformers_ICCV_2023_paper.pdf#page=1) |
| [Grid](design-patterns.md#grid) | [TokenVerse Fig. 7](https://arxiv.org/pdf/2501.12224v1#page=8) · [ControlNet Fig. 7](https://openaccess.thecvf.com/content/ICCV2023/papers/Zhang_Adding_Conditional_Control_to_Text-to-Image_Diffusion_Models_ICCV_2023_paper.pdf#page=6) |
| [Event](design-patterns.md#event) | [ALOHA · ACT Fig. 4](https://roboticsproceedings.org/rss19/p016.pdf#page=4) · [Video Depth Anything Fig. 1](https://openaccess.thecvf.com/content/CVPR2025/papers/Chen_Video_Depth_Anything_Consistent_Depth_Estimation_for_Super-Long_Videos_CVPR_2025_paper.pdf#page=1) · [Dreamer Fig. 5](https://pmc-oa-opendata.s3.amazonaws.com/PMC12003158.1/PMC12003158.1.pdf#page=6) |
| [Delta](design-patterns.md#delta) | [CLIP Fig. 4](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=5) · [ConvNeXt Fig. 2](https://openaccess.thecvf.com/content/CVPR2022/papers/Liu_A_ConvNet_for_the_2020s_CVPR_2022_paper.pdf#page=3) |
| [Facets](design-patterns.md#facets) | [Aurora Fig. 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC12119322.1/PMC12119322.1.pdf#page=5) · [Pangu-Weather Fig. 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC10356604.1/PMC10356604.1.pdf#page=3) |
| [Join](design-patterns.md#join) | [Kilosort4 Fig. 5](https://pmc-oa-opendata.s3.amazonaws.com/PMC11093732.1/PMC11093732.1.pdf#page=7) · [ReVISit 2 Fig. 4](https://www.sci.utah.edu/~vdl/papers/2025_vis_revisit_accessible.pdf#page=6) |
| [Matrix](design-patterns.md#matrix) | [Rastermap Fig. 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC11706777.1/PMC11706777.1.pdf#page=3) · [FlyWire Fig. 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC11446842.1/PMC11446842.1.pdf#page=8) |
| [Maps](design-patterns.md#maps) | [Canopy height Fig. 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC10627820.1/PMC10627820.1.pdf#page=5) · [Global Fishing Watch Fig. 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC10764273.1/PMC10764273.1.pdf#page=4) |
| [Claim](design-patterns.md#claim) | [AlphaFold Fig. 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC8371605.1/PMC8371605.1.pdf#page=2) · [FlashAttention Fig. 1](https://proceedings.neurips.cc/paper_files/paper/2022/file/67d57c32e20fd0a7a302cb81d36e40d5-Paper-Conference.pdf#page=2) · [Segment Anything Fig. 7](https://openaccess.thecvf.com/content/ICCV2023/papers/Kirillov_Segment_Anything_ICCV_2023_paper.pdf#page=8) |
