"""Write parts_list.csv (BrickLink id, name, colour, qty) and run the structural checks.

    python lego/make_parts_list.py

Adds the cobblestone floor tiles the same way the booklet build did (build.add_cobbles(364)),
so the counts match what was ordered.
"""
import os, sys, csv, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build, model
from catalog import C

build.add_cobbles(364)
rep = build.run_checks()
tot = collections.Counter((p.bl, p.color) for p in model.parts if p.bom)
with open(os.path.join(HERE, 'parts_list.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['bricklink_id', 'name', 'color', 'qty'])
    for (bl, c), q in sorted(tot.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        w.writerow([bl, C[bl][0] if bl in C else '', c, q])
print(f'{sum(tot.values())} pieces in {len(tot)} lots, {max(p.step for p in model.parts)} steps')
for k, v in rep.items():
    if k != 'connections':
        print(f'{k}: {len(v)}')
