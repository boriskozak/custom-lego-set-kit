# 3. Pets: photo to printable 3MF

```
your photos ──> figure-study image ──> Meshy image-to-3D ──> textured GLB ──> petfig.py ──> painted 3MF
   (2-4)          (image model)           (with texture)                       (+ preview, report)
```

## Step 1: a clean reference image per pet

Image-to-3D is only as good as the picture. What worked: **one pet per image, plain white background, side or three-quarter view, whole body, toy proportions.** Prompts in [prompts/02-pet-reference.md](../prompts/02-pet-reference.md).

- Chunky legs. Real dog legs at 20 mm tall are under 2 mm thick and will snap. Ask for "stocky, slightly chibi" proportions.
- Mouth closed or tongue small. Open mouths make thin jaws and caves the printer can't do.
- Eyes as simple dark dots. Fancy irises become specks smaller than the nozzle.
- Exaggerate the markings you care about (Mo's black ears and grey patches). Subtle markings vanish at 20 mm.
- Make 3 or 4, pick one. "Turnaround" or "model sheet" prompts give a nice multi-view sheet, but crop to a single view before Meshy.

## Step 2: Meshy

Prompt notes in [prompts/03-meshy.md](../prompts/03-meshy.md).

- Image-to-3D, with texture on.
- Download the **textured GLB** (`..._texture.glb`). The `..._generate.glb` has no texture and the pipeline can't colour it.
- Our source GLBs are in `models/source-glb/` if you want to test the pipeline before making your own.

## Step 3: `pipeline/petfig.py`

```bash
python pipeline/petfig.py configs/george.json
```

What it does, and why each step exists (each one is a speed bump we hit):

| Step | Why |
|---|---|
| Rotate Y-up to Z-up | glTF is Y-up. Slicers are Z-up. Skip this and the dog lies on its side |
| Scale to `size_mm` along `size_axis` | Meshy units are arbitrary |
| Voxel rebuild at `voxel_mm` (0.06) | AI meshes have holes and self-intersections. Voxelising makes it solid and watertight |
| Cut a flat base (`base_cut_mm`) | So it stands, and so the first layer is a clean footprint |
| Sample the texture per face, snap to the nearest palette colour (in Lab space) | Turns the photo-real texture into 2 to 4 filament colours |
| Subdivide along colour borders and re-sample (`refine_levels`) | Crisp eyes and noses instead of jaggy triangles |
| Force the bottom `force_base_below_mm` to the base colour | George had gold on the underside of his paws. Each speck on layer 1 is a filament swap |
| Absorb islands smaller than about line width squared (`min_island_mm2`) | A 0.05 mm² speck prints as nothing but still costs a swap |
| Optional catchlights | A white dot (r ≈ 0.22 mm, about one line width) in each eye. Brings the face alive |
| Write a Bambu 3MF with `paint_color` per triangle, a preview PNG and a report | The report gives you the colour change count **before** you slice |

### Config

```json
{
  "name": "george",
  "glb": "../models/source-glb/george_meshy_figure_study.glb",
  "size_mm": 36, "size_axis": "length",
  "palette": [
    {"slot": 1, "name": "white", "rgb": [245,240,232], "also": [[220,120,130]]},
    {"slot": 2, "name": "gold",  "rgb": [205,150,70],  "also": [[170,110,50],[230,190,120]]},
    {"slot": 3, "name": "black", "rgb": [25,22,22],    "also": [[75,50,35]]}
  ],
  "base_slot": 1,
  "catchlights": {"eye_slot": 3, "white_slot": 1, "radius_mm": 0.22}
}
```

- `slot` is the filament slot in Bambu Studio. Slot 1 is the object's own filament.
- `also` lists extra colours that should land in that slot. That's how George's pink tongue goes white (to paint later) and his brown eyes go black.
- `remap` moves a whole slot to another after classification, for example `{"4": "2"}` to merge copper into grey and drop a colour.
- `base_slot` is the colour for feet and the first layers. Pick the colour of the feet.

### Read the report before anything else

```json
"size_mm": [11.23, 36.07, 22.09],
"layers_with_colour": {"2": 104, "3": 39},
"approx_filament_changes": 143
```

Rule of thumb from our prints on a P1S + AMS: changes, not geometry, set the print time. George single colour was **30 minutes**. George with four colours and 159 to 222 changes was **12 to 18 hours** depending on purge settings. Over about 100 changes, cut a colour and paint it.

## The sizes we used

Minifig scale (a minifig is about 40 mm tall).

| Pet | L x W x H | Printed as |
|---|---|---|
| George | 36.0 x 11.2 x 22.0 mm | 3 colours (white, gold, black), white tongue; also printed single colour white and gold |
| Mo | 21.9 x 9.8 x 19.5 mm | 3 colours (white tongue), or 2 colours with grey and copper painted |
| Ruby (sitting) | about 12.4 x 18.9 x 18.9 mm (her final size wasn't recorded; this matches Mo's height) | single colour black |
| Ziggy (betta) | 22.0 x 4.5 x 10.8 mm | single colour, 3.5 mm socket underneath |

## Ziggy: the betta

The fish took more rounds than any dog. What we learned:

- Bettas are all fins. Real fins are paper thin. At 22 mm long they need to be about **0.5 mm thick** minimum, sculpted and chunky, or they don't print.
- A **plakat** (short-fin) betta reads better at this size than a long-finned veil tail.
- Give the model a **socket** underneath so it sits on a stand. Ours is a 3.5 mm centred socket that slips over a clear LEGO 4L bar (Bar 4L, about 3.2 mm diameter), with a bit of glue. A clear bar makes him look like he's swimming.
- Print him **whole**, not in halves. Halves meant gluing, and nobody wants to glue a fish.
- We made two versions: one by converting a Meshy model with the pipeline, one built by another agent (Astra), which also made a 120 mm master (`ziggy_120mm_reference.stl`). Astra's was objectively better: more detail survived, cleaner fins. It's `models/ziggy/ziggy_22mm_socket_RECOMMENDED.stl`.

## Gotchas

- **Memory.** Voxelising at 0.06 mm needs a few GB of RAM, and it grows with size cubed. A 30 mm Ruby ran out of memory on a 7 GB machine; at 19 mm she was fine. Run one pet at a time.
- **Sitting vs standing.** Size a sitting pet by `height`, a standing one by `length`. Ruby sized by length came out 30 mm tall.
- **Mesh size.** Output is about 1 to 1.5 million triangles. Bambu Studio handles it, it's just slow to load.
- **The texture lies a little.** Meshy bakes lighting into the texture, so shaded white fur reads as grey. That's what `also` is for. Check the preview, then add the shadow colour to the right slot.
