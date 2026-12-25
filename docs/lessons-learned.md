# Lessons learned: every speed bump

If you read one file, read this one. Each line cost us anywhere from an hour to a day.

## Planning

- **Order long-lead stuff in week one:** bricks, booklet, box. Printing and painting can run while you wait.
- **One concept image rules everything.** Pick it before designing. Box, booklet and build all chase it.
- **Decide early what's printed vs stock.** We started with brick-built dogs and a stock fish, then switched to printed pets. Fine, but keep the model and parts list in sync when you change.

## Set design

- **Parts must exist in your colour with real sellers.** Check every lot on BrickLink before you finalise.
- **Check in BrickLink Studio before buying.** Code checks support; Studio shows you it looks right.
- **Small parts float in art, not in real life.** Every plant, wand and flag needs a real connection.

## BrickLink

- **Sellers send wrong parts** (2x3 instead of 2x4) **and may not reply.** Order spares. Have a fallback design the same day.
- **Check bags on a high-contrast surface, parts on their sides.** Bricks, plates and tiles look the same from above.
- **Shake every bag out.** Parts hide in corners.
- **Count small rounds by hand.** Photo counts of 1x1 rounds are unreliable.

## Pets: image to 3D

- **One pet, white background, side or three-quarter view.** Multi-view sheets confuse image-to-3D.
- **Chunky legs.** 2.5 mm legs broke. Ask for stocky toy proportions from the start.
- **Download the textured GLB**, not the "generate" one.
- **Rotate Y-up to Z-up.** glTF and slicers disagree.
- **Voxelise to fix AI mesh junk** (holes, self-intersections).
- **Absorb tiny colour islands.** Sub-line-width specks print as nothing and cost a filament change each.
- **Force the feet to one colour.** Gold on George's paw undersides meant swaps on layer 1.
- **Map shadows to the right colour.** Baked lighting turns white fur grey. Use the `also` list.
- **Map tongues and eye colours to white,** then paint.
- **Ziggy:** fins at least 0.5 mm, plakat shape, a socket for a clear bar, print whole. Another agent's version beat our pipeline conversion; use the best one, not your own.

## Slicing (Bambu Studio)

- **Add filament slots before importing,** or the paint vanishes. Say no to loading the file's settings.
- **Count colour changes before printing.** 159 to 222 changes = 12 to 18 h. Zero = 30 min.
- **Purge: Re-calculate, then lower only "into black".** Low purge out of black stains everything.
- **Prime volume is in Filament settings.** 30 → 15.
- **Prime tower width is greyed out while Rib wall is on.**
- **Brim width is greyed out until you set "Outer brim only".**
- **Normal supports, build plate only** on a 0.2 nozzle. Slim tree supports wobble; "everywhere" wraps legs.
- **0.2 mm nozzle:** 0.10 to 0.14 mm layers, 0.22 mm line width.

## Printer

- **Loose part cooling fan** = melted heads and supports fused into a film. Check the fan first.
- **Loose heater connector** = heater error mid-print.
- **AMS slot won't feed any colour** = debris in that slot's gears.
- **Specks and dots** = the spool (silk or damp), before you blame the nozzle.
- **Phantom external filament error** = power cycle, push through and pull back by hand, reload.
- **PLA Basic at 220, not silk at 210,** for thin legs.
- **Nozzle swaps are fiddly.** If the screw won't thread, it isn't lined up straight. Back it out and line it up, don't force it. Batch all your 0.2 prints so you swap once.

## Painting

- **Blot the brush nearly dry.** Water is what makes paint run.
- **Thin on the palette, two thin coats.**

## Booklet and box

- **Saddle stitch pages: multiple of 4.**
- **Box: design on the vendor dieline, lid at 400 PPI** (5800 x 4172 px for a 14 x 10 lid with bleed).
- **Put real text over the art.** Image models misspell.
- **Upload the final art before paying.** Swapping after meant emailing support.

## Working with agents

- **Use two agents for taste and checking.** Another agent (Astra) built the better Ziggy and the box art. Comparing outputs honestly beat defending our own.
- **Send photos, not descriptions.** Bag checks, toolhead problems and failed prints were all solved faster from a photo.
- **When a number looks wrong, it usually is.** Make the agent re-check against the file, not argue.
