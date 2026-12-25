# AGENTS.md: playbook for building a custom LEGO gift set

You're an AI agent helping a person build a custom LEGO set: real bricks, 3D-printed pets, a printed booklet and a printed box. This file is your plan. The human-facing version is [README.md](README.md). The details of each phase are in [docs/](docs/).

The first build took about a month of steering. Most of that was avoidable. The traps are written down below. Follow them.

## Ground rules

- **Never buy, pay or check out.** Fill carts, build order lists, and hand the human the final click.
- **Never type or ask for passwords.** The human signs in to BrickLink, Meshy, Vistaprint, UPrinting and so on.
- **Ask before sending email** (for example to a BrickLink seller about a wrong part). Draft it, show it, wait for a yes.
- **Don't guess physical facts.** Part dimensions, printer settings and vendor specs change. Look them up or measure. If you can't verify a number, say so.
- **Keep a checklist file** (parts, prints, orders) and update it as the human reports progress. They will send photos. Count from the photos.

## Phases and gates

Work in this order. Each phase has a gate. Don't start the next phase until the gate passes, except where noted (orders with long lead times go early).

### 0. Interview (one round, short)

Ask for:
- Who it's for and the occasion date. Work back from it: printed booklet and box take about 2 weeks door to door, BrickLink 1 to 2 weeks.
- Theme and place. One inside joke or nod.
- Pets or people to include, with 2 to 4 photos each (side view helps most).
- Their printer, nozzles on hand, and AMS or not. Their filament colours.
- Budget roughly, and footprint (ours: 24 x 10 studs).

### 1. Concept art

Use [prompts/01-concept-art.md](prompts/01-concept-art.md). Get 3 to 4 options, let the human pick one. This picture is the north star for the set, the box and the booklet cover.

**Gate:** human picks one image.

### 2. Design the set as code

See [docs/01-design-the-set.md](docs/01-design-the-set.md) and [lego/model.py](lego/model.py). Every part is `add(bricklink_id, colour, x, y, z, rot)` on a stud grid inside a `step(n)`.

- Check every part rests on something placed in an earlier or same step (the build-order check in `lego/booklet.py` does this).
- Only use parts that exist **in that colour** on BrickLink with real sellers. Rare part-colour combos stall the order.
- Have the human open the exported model in **BrickLink Studio** and eyeball it before buying.

**Gate:** zero build-order problems, Studio check done, human approves the render.

### 3. BrickLink order

See [docs/02-bricklink.md](docs/02-bricklink.md). Build a wanted list from `parts_list.csv`. Add 1 or 2 spares of small, critical or easy-to-lose parts. Minimise the number of sellers.

**Gate:** human places the orders (they click buy, not you).

Then, as bags arrive: the human dumps each bag on a high-contrast surface, spread out, parts on their sides, and sends a photo. You tick the checklist. Expect mistakes (we got 2x3 bricks instead of 2x4).

### 4. Pets: image → 3D → 3MF

See [docs/03-pets-to-3d.md](docs/03-pets-to-3d.md) and [prompts/02-pet-reference.md](prompts/02-pet-reference.md), [prompts/03-meshy.md](prompts/03-meshy.md).

1. Make one clean "figure study" image per pet: single pet, side or three-quarter, plain white background, toy-like proportions, chunky legs.
2. Meshy image-to-3D with texture. Download the **textured** GLB.
3. Write `configs/<pet>.json` (size, palette, base colour) and run `python pipeline/petfig.py configs/<pet>.json`.
4. Show the human `out/<pet>_preview.png` and the report: size, slots used, **approx filament changes**.

**Gate:** human approves the preview and the swap count. If changes are over about 100, propose fewer colours and painting the rest. A 4-colour dog was 18 hours; the same dog single colour was 30 minutes.

### 5. Printing

Read [docs/04-printing.md](docs/04-printing.md) **before** the first print. The big ones:

- Set up filament slots in Bambu Studio **before** importing the 3MF, or the paint is dropped.
- Base and feet must be one colour (the base colour), or layer 1 has swaps.
- On a 0.2 mm nozzle: 0.10 to 0.14 mm layers, 0.22 mm line width, normal (grid) supports on build plate only.
- Purge: hit Re-calculate, then lower only the "into black" column. Don't lower purge out of black.
- Legs thinner than about 3 mm break. Use PLA Basic, not silk, and thicken legs if needed.

When a print fails, diagnose before reprinting: hardware (loose fan or heater connector, AMS jam, partial clog), filament (silk or damp spool), or slicer. Ask for photos of the toolhead, the prime tower and the first layer.

### 6. Painting

[docs/05-painting.md](docs/05-painting.md). Print details white (tongues, eye highlights) so they can be painted.

### 7. Booklet and box

[docs/06-booklet-and-box.md](docs/06-booklet-and-box.md). Order these the same week as the bricks.

- Booklet: letter size PDF, saddle stitched, page count a multiple of 4. Vistaprint.
- Box: UPrinting mailer box 14 x 10 x 4 in. Download their dieline first, design to it, and upload the **final** high-res art before paying. Swapping art after payment took an email to support.

**Gate:** human approves the proofs.

## Known traps (the speed bumps)

The full list with fixes is in [docs/lessons-learned.md](docs/lessons-learned.md). Top ten:

1. Bambu Studio drops per-triangle paint if the project has fewer filament slots than the 3MF uses.
2. Colour swaps, not geometry, decide print time. Count them before printing.
3. Stray colour on the bottom faces (George had gold on his paw undersides) costs swaps on layer 1 and wastes filament.
4. Colour islands smaller than the line width print as nothing but still cost a swap. The pipeline absorbs them.
5. Purge set too low out of black stains every light colour after it.
6. Slim tree supports wobble on a 0.2 nozzle. Use normal supports, build plate only.
7. A loose part cooling fan gave melted heads and supports fused into a white film. Check the fan before blaming settings.
8. One AMS slot refused to feed any colour. It was debris in the slot's gears.
9. Silk or damp filament printed in dots and specks. Swap the spool before doing a cold pull.
10. BrickLink sellers send wrong parts and may not answer email. Order spares; have a fallback part ready.

## What to report back

At each gate, send: what's done, the one decision you need, and the next step. Short. The human is busy.
