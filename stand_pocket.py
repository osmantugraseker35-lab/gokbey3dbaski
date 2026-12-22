"""Monte konumdaki tekerleklerden (gokbey.ASM) zemin temas alani: z=0..0.8 mm kesitlerinin birlesimi + 0.3 mm boşluk.
Cikti: stand_pocket.json (stand koordinatlari: x, teker acikliginin ortasina gore; mm)."""
import json, os, sys
import numpy as np
from manifold3d import CrossSection, JoinType

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gokbey           # parcalari monte konumunda (mm) verir

DEPTH, GAP = 0.8, 0.3
g = gokbey.ASM["7_burun_teker"] + gokbey.ASM["8_ana_teker_sol"] + gokbey.ASM["9_ana_teker_sag"]
sec = CrossSection()
for z in np.linspace(0.01, DEPTH, 9):
    sec = sec + g.slice(float(z))
x0, _, x1, _ = sec.bounds()
xc = (x0 + x1) / 2
sec = sec.offset(GAP, JoinType.Round, 2, 24).simplify(0.02)
polys = [(p - [xc, 0]).round(3).tolist() for p in sec.to_polygons()]
json.dump({"xc": xc, "polys": polys, "depth": DEPTH, "gap": GAP}, open(os.path.join(HERE, "stand_pocket.json"), "w"))
print("xc", round(xc, 2), "yuva", len(polys), "sinir", np.round(sec.bounds(), 2).tolist())
