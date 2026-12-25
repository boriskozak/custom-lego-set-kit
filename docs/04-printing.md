# 4. Printing the pets

Hardware we used: Bambu Lab P1S with an AMS (4 slots), 0.2 mm nozzle for the pets, PLA. Everything here is from real failures. Your printer may differ; the order of checks still holds.

## Before you import: filament slots first

**Bambu Studio throws away per-triangle paint if the project has fewer filament slots than the 3MF uses.** No warning. You just get a one-colour model.

1. New project.
2. Add filament slots until you have as many as the report's `slots_used` (or sync from the AMS).
3. File > Import > the 3MF.
4. If it asks to load the file's settings, say **no**.
5. Check the paint is there (colour painting view) before slicing.

Paint codes the pipeline writes: slot 1 = unpainted, slot 2 = `8`, slot 3 = `0C`, slot 4 = `1C`.

## 0.2 mm nozzle settings that worked

| Setting | Value | Why |
|---|---|---|
| Layer height | 0.10 to 0.14 mm | Detail on a 20 mm dog. 0.14 is the sweet spot for time |
| Line width | 0.22 mm | Matches the nozzle |
| Supports | Normal (grid), **on build plate only** | Slim tree supports wobbled and got knocked over on the 0.2. "Everywhere" supports wrapped around legs and were hell to remove |
| Brim | Type "Outer brim only" | The brim width box is greyed out until you pick a type |
| Prime tower | On for multi-colour | Width is greyed out while **Rib wall** is on. Turn rib wall off to make it smaller |
| Prime volume | 15 (was 30) | It's in **Filament** settings, not Process. Cuts tower size |
| Nozzle temp | 220 °C for PLA Basic | We went down to 210 at one point. Mo's legs snapped. Back to 220 |

### Purge (flushing volumes)

This one bit us twice.

1. Open the flushing volume table and hit **Re-calculate**.
2. Then lower **only the "into black" column** (to about 80). Going into black, a bit of leftover colour doesn't show.
3. **Don't lower purge out of black.** We did, and black stained George's gold and white. Bambu's own numbers for his black-to-other flushes were 632, 557 and 519. That's what it takes.

Purge also adds up fast. One George slice showed 1 h 44 m of purging alone and a prime tower at 22% of the filament.

## Print time is colour changes

| Same dog | Changes | Time |
|---|---|---|
| George, 4 colours | 159 to 222 | 12 to 18 h |
| George, tower off | | about 16 h |
| George, 4 colours, after purge tuning | | about 7 h |
| George, single colour | 0 | 30 min |
| Mo, 4 colours | | 19 h, so we simplified to 3 and 2 |
| Ruby, single colour | 0 | about 6 min |

Each swap on an AMS means cut, retract, load, purge. A tool-changer printer (one nozzle per colour) swaps in seconds and needs far less purge, so if you have one, multi-colour gets cheap. On an AMS, print fewer colours and paint the rest.

## Order of prints

- Single-colour pets first. Quick wins, and they tell you if the printer is healthy.
- Do all the 0.2 mm nozzle prints in one go before swapping nozzles back.
- If a print has a lot of one colour, load the AMS so that colour is slot 1 (unpainted).

## When it goes wrong: what each symptom was

| Symptom | What it was | Fix |
|---|---|---|
| Heater error 0300-8008, hotend stopped heating | Loose heater connector on the toolhead | Reseat it with the printer off |
| Hotend fan error 0300-8010 | Fan connector or fan | Reseat, check it spins |
| Melted heads, supports fused into a white film, fuzzy surface | **Loose part cooling fan** | Tighten it. Then reprint with the normal purge table |
| One AMS slot won't pull any colour (gold, then brown, same slot) | A stuck piece of filament in that slot's feeder gears | Pull the slot's feeder apart, clear it |
| Printer keeps pulling a colour on layer 1 | Paint on the bottom faces | Force the base colour (the pipeline does this) |
| Brown "not loaded" over and over around layer 127 to 149, had to hand feed | Feeding issue on that spool or slot | Check the spool for tangles, check the slot as above |
| Specks and dots of filament, prime tower fine then specks of gold at the top, first layer of paws in dots | That **gold spool** (silk or damp filament) | Swap the spool. Silk PLA is also brittle for thin legs |
| Phantom error 07FF-8003, "external filament" stuck, "feeding" forever | Confused filament state | Power cycle. Push the filament through by hand, pull it back out, reload from the AMS |
| Possible partial clog | | Cold pull (see the Bambu wiki for the P1S cold pull steps) |
| A support got knocked off the plate, the base was hard to scrape off | Wobbly slim tree supports plus the fan issue | Normal supports, build plate only |
| Mo's legs broke (2.5 mm thick) | Silk filament, 210 °C, and support removal | PLA Basic at 220, build-plate-only supports, glue the broken one |

Leaving the door open is fine for PLA. It wasn't the cause of anything.

## Diagnose before you reprint

A failed 7 hour print plus a blind reprint is 14 hours. Before reprinting, look at:
1. **The prime tower.** Clean tower, bad part: slicer or geometry. Tower goes bad partway: filament or feeding.
2. **The first layer.** Specks or dots: filament or nozzle.
3. **The toolhead.** Wiggle the part cooling fan and the connectors.
4. **The spool.** Silk and damp spools caused more grief than settings.
