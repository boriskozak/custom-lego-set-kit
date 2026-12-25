# Meshy image-to-3D

Settings that worked:
- **Image to 3D**, one clean single-view image from `02-pet-reference.md`.
- **Texture on.** The pipeline colours the print from the texture.
- Download the **GLB with texture** (`..._texture.glb`). The `..._generate.glb` has no colours.

What to check before you take it to the pipeline:
- The back side. Image-to-3D guesses the side you didn't show. Bad guesses (a lump on the back, a missing tail) mean regenerate, or use a three-quarter view instead of pure side.
- The legs. If they're fused or noodle-thin, regenerate with "thicker legs" in the image prompt. The pipeline can thicken a little (`min_feature_mm`), but it can't invent a leg.
- The face. Eyes, nose and tongue should be clear blobs of colour in the texture.

Our results from the first build (all in `models/source-glb/`):

| File | Became |
|---|---|
| `george_meshy_figure_study.glb` | George (this one, not the turnaround) |
| `george_meshy_turnaround.glb` | Another George option we didn't use |
| `mo_meshy.glb` | Mo |
| `ruby_meshy.glb` | Ruby |
| `ziggy_meshy_betta_montage.glb` | An early Ziggy try. The final Ziggy was built by another agent |

Next: [docs/03-pets-to-3d.md](../docs/03-pets-to-3d.md), step 3.
