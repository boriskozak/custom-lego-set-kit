# models/

## dogs/

| File | What | Slots |
|---|---|---|
| `george_3colour_white_tongue_PRINTED.3mf` | The George we printed. 36 x 11.2 x 22 mm | 1 + `8` + `0C` (3 colours). Tongue is white, paint it |
| `mo_3colour.3mf` | Mo, 3 colours. 21.9 x 9.8 x 19.5 mm | 1 + `8` + `0C`. An earlier save, from before his tongue went white |
| `mo_2colour_paint_later.3mf` | Mo, white body with black head markings only. Paint the rest | 1 + `8` |
| `ruby_single_colour.3mf` | Ruby, single colour, from `configs/ruby.json` | 1 |

Paint codes: unpainted = slot 1, `8` = slot 2, `0C` = slot 3, `1C` = slot 4. Set up that many filament slots in Bambu Studio **before** importing, or the colours are dropped.

## ziggy/

| File | What |
|---|---|
| `ziggy_22mm_socket_RECOMMENDED.stl` | The one to print. 22 x 4.52 x 10.83 mm, fins about 0.5 mm, centred 3.5 mm socket underneath for a clear LEGO bar. Print whole, single colour |
| `ziggy_120mm_reference.stl` | Big master version. Handy for painting reference or a desk toy |

## source-glb/

The Meshy GLBs (with texture) we started from. Run them through `pipeline/petfig.py`.
