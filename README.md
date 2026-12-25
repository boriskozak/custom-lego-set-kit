# custom-lego-set-kit

Make a one-of-a-kind LEGO set as a gift, with AI doing the heavy lifting. You get real bricks, 3D-printed versions of your own pets, a printed instruction booklet and a printed retail-style box.

This repo is the kit from the first one we built: **"Hillary Potter, Hogwarts Clock Tower Edition"**, a Christmas 2026 gift. It's a stone clock tower and arches on a 24 x 10 stud base, a wizard minifig, and our three dogs (George, Ruby, Mo) plus Ziggy the betta in a tank.

![Concept art](images/concept_art.png)

It works. People who see it want one. It also took a *lot* of steering, so this repo writes down every speed bump so you (or your agent) don't hit them again.

> **Using an AI agent?** Point it at [`AGENTS.md`](AGENTS.md). It's the playbook: the phases, what to ask you, and the traps.

---

## What you end up with

| Piece | How it's made | What it cost us |
|---|---|---|
| The set (about 350 parts, 28 steps) | Designed as code with an agent, parts bought on BrickLink | BrickLink parts plus shipping from several sellers |
| Pet figures (dogs about 20 to 36 mm) | AI image, then Meshy image-to-3D, then [`pipeline/petfig.py`](pipeline/petfig.py), then a Bambu printer | Filament, and a lot of print time if you go multi-colour |
| Instruction booklet | Rendered step pages to a letter-size PDF, printed by Vistaprint | $42.10 with shipping, one copy |
| Box | AI box art on UPrinting's mailer box dieline | $32.01 with shipping, one box |

## The steps

1. **Pick the concept.** A place that means something, a theme, your pets, one wink only the recipient gets (ours: a green flag with a white eagle on the tower, for an Eagles fan). Get concept art first. [prompts/01-concept-art.md](prompts/01-concept-art.md)
2. **Design the set as code.** Every part is a line in [`lego/model.py`](lego/model.py) on a stud grid. The agent checks that every brick sits on something and generates the steps and parts list. Then check it in BrickLink Studio before buying. [docs/01-design-the-set.md](docs/01-design-the-set.md)
3. **Buy the bricks on BrickLink** and check them off bag by bag. Expect at least one wrong part. [docs/02-bricklink.md](docs/02-bricklink.md)
4. **Make the pets.** Photo of your pet → AI "figure study" image → Meshy image-to-3D → `petfig.py` → 3MF with colours painted on. [docs/03-pets-to-3d.md](docs/03-pets-to-3d.md)
5. **Print them.** This was the single biggest time sink. Read this before you print anything. [docs/04-printing.md](docs/04-printing.md)
6. **Paint the details** you didn't want to print as colour swaps. [docs/05-painting.md](docs/05-painting.md)
7. **Booklet and box.** Vistaprint saddle-stitch booklet, UPrinting 14 x 10 x 4 in mailer box. [docs/06-booklet-and-box.md](docs/06-booklet-and-box.md)

The short version of everything that went wrong is in [docs/lessons-learned.md](docs/lessons-learned.md). Read that one if you read nothing else.

## Timeline that worked

Order the long-lead stuff first. BrickLink parts come from several sellers and take one to two weeks. The box and booklet were ordered the same day (Nov 27) and both arrived by Dec 9 to 10.

| When | What |
|---|---|
| Week 1 | Concept art, set design, Studio check, BrickLink order |
| Week 1 | Pet images, Meshy models, pipeline |
| Week 2 | Box art and booklet. Order both (about 2 weeks door to door) |
| Weeks 2 to 3 | Bricks arrive. Check bags. Chase wrong parts |
| Weeks 2 to 4 | Print pets. Reprint pets. Paint pets |

## The pets

| | Size (L x W x H) | Colours | Notes |
|---|---|---|---|
| George (golden retriever) | 36.0 x 11.2 x 22.0 mm | white, gold, black | White tongue, so it can be painted pink |
| Mo (Aussie) | 21.9 x 9.8 x 19.5 mm | 3-colour or 2-colour | 4-colour was a 19 hour print. We simplified |
| Ruby (black spaniel, sitting) | 12.4 x 18.9 x 18.9 mm | black only | Single colour prints in about 6 minutes. Size is our best guess, we didn't record hers |
| Ziggy (betta) | 22.0 x 4.5 x 10.8 mm | single colour | 3.5 mm socket underneath, sits on a clear LEGO bar |

| George | Mo, 3 colours | Mo, 2 colours | Ziggy |
|---|---|---|---|
| ![](images/george_printed_preview.png) | ![](images/mo_3colour_preview.png) | ![](images/mo_2colour_preview.png) | ![](images/ziggy_preview.png) |

## What the pipeline makes

Straight out of `petfig.py` with the configs in this repo:

![George](images/pipeline_george.png)
![Mo](images/pipeline_mo.png)
![Ruby](images/pipeline_ruby.png)

## The box

![Box dieline proof](images/box_dieline_proof.png)

## Repo map

```
AGENTS.md            the agent playbook (start here if you're an agent)
docs/                the how-to, one file per phase, plus lessons-learned.md
prompts/             image, 3D and agent prompts, as templates
pipeline/petfig.py   textured GLB -> colour-painted, printable Bambu 3MF
configs/             one JSON per pet (size, palette, cleanup)
models/dogs/         the 3MFs we actually printed
models/ziggy/        the betta (use the 22 mm socket one)
models/source-glb/   the Meshy GLBs we started from
lego/                the set as code, plus parts_list.csv
images/              previews, concept art, box proof
```

## Quick start for the pet pipeline

```bash
pip install trimesh manifold3d scipy scikit-image networkx pillow rtree fast_simplification vtk
python pipeline/petfig.py configs/mo.json
# -> out/mo.3mf, out/mo_preview.png, out/mo_report.json
```

Before you import the 3MF into Bambu Studio, add enough filament slots for the colours in the report. **If you import first, Bambu silently drops all the paint.** Details in [docs/04-printing.md](docs/04-printing.md).

## A note on names

LEGO is a trademark of the LEGO Group, and Hogwarts belongs to Warner Bros. This is a personal, one-off gift project with no connection to either. Make your own theme; the method works for anything.
