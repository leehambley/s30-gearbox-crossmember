# freecadcmd scripts/verify.py : read the STEP files back and probe the central hole
import Part, os
from FreeCAD import Vector as V
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
for nm in ("original", "modified"):
    s = Part.read(os.path.join(here, f"gearbox_bracket_{nm}.step"))
    sol = s.Solids[0]
    def inside(p): return sol.isInside(V(*p), 0.01, True)
    # probe along the hole axis through the sheet at several y offsets (top surface is z~0 near the hole)
    print(nm, "solids", len(s.Solids), "valid", s.isValid(), "vol %.0f" % s.Volume, "bbox", [round(x, 1) for x in (s.BoundBox.XMin, s.BoundBox.XMax, s.BoundBox.YMin, s.BoundBox.YMax, s.BoundBox.ZMin, s.BoundBox.ZMax)])
    row = []
    for y in (-8, -5.5, -3, 0, 3, 5.5, 8):
        row.append("y=%+.1f:%s" % (y, "solid" if inside((0, y, -1.2)) else "HOLE"))
    print("  probe x=0, z=-1.2 :", "  ".join(row))
