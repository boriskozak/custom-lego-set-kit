# 1. Design the set

## Start from one picture

Get concept art first ([prompts/01-concept-art.md](../prompts/01-concept-art.md)) and pick one. Everything downstream (the build, the box, the booklet cover) chases that one image. Ours was a sandstone clock tower with two pointed arches, a cobblestone floor with bare grey studs showing, snowy trees, the dogs lined up in front, a fish tank on the left.

Treat the image as a mood, not a blueprint. Image models get proportions and part counts wrong, and some "bricks" in the picture don't exist.

## Turn it into code

Ask your agent to write the set as a list of parts on a stud grid. See [lego/model.py](../lego/model.py) for the real thing. Pattern:

```python
step(1)
for x in (0, 6, 12, 18):
    add('3033', 'Dark Bluish Gray', x, 0, 0, rot=90, conn='base')   # 6x10 plates make the 24x10 base
step(2)
add('3832', 'Light Bluish Gray', 0, 0, 1, rot=90)
```

Why code instead of just Studio:
- The agent can count, check and change it in seconds.
- Every part has a step, so the booklet and parts list fall out of it.
- "Make the tower one brick taller" is a two-line diff.

## Rules we ended up giving the agent

- **Only parts that exist in that colour**, with real sellers on BrickLink. Look each one up. Some part and colour combos have one seller or none.
- **Everything rests on something** placed in the same or an earlier step. `python lego/make_parts_list.py` checks it.
- **No floating decor.** Plants, wands and flags need a real connection (bar, clip, open stud).
- **Small steps.** The booklet splits each step into sub-steps of about 8 parts, by layer. Wordless, LEGO style: new parts in full colour, earlier parts faded.
- **Leave studs showing** where the concept shows them. A fully tiled floor looked wrong next to the art.
- **Minifig scale.** The dogs are sized next to a minifig (about 40 mm tall). George is 22 mm tall, Mo 19.5 mm.

## Check it in BrickLink Studio

Before buying, open the model in BrickLink Studio. It's free, and it catches what code misses: parts not sold in that colour, weird clutch, things that look fine on a grid but wrong in 3D. We did this before ordering.

## The custom bits

Some things on the box art aren't stock parts. Decide early which ones you'll print, which you'll fake with stock parts, and which you'll drop:

| In the art | What we did |
|---|---|
| Golden snitch | Stock winged part (37704, Pearl Gold) in the open stud of a clear 1x1 round brick, so it floats |
| Eagle flag on the tower | Stock flag (2335) on a bar, marked as a custom print (dark green, white eagle). Shown dark green in the booklet |
| Wizard minifig | Stock parts. Torso marked as a custom print blank |
| The three dogs | Started brick-built (steps 25 to 27 in `model.py`), replaced by 3D prints ([03-pets-to-3d.md](03-pets-to-3d.md)) |
| Betta in a tank | Started as a stock fish; replaced by printed Ziggy on a clear bar inside clear panels |
