# 3D-printable welding/tack fixture: two free-standing end towers (left/right, each holds one end cylinder + knee + the end of the seat tube; the seat tube floats between them) and an optional
# 100 mm spacer plate (centre) that dowels between the towers to set their spacing (4 mm pins in 4.2 mm sockets).
# Run after build_box_bracket.py:  freecadcmd scripts/build_fixture.py     env: BORE=34.1 (poly bush bore, CHANGE if remeasured) CLR=0.4
import FreeCAD as App, Part, os, sys, math, struct
from FreeCAD import Vector as V
sys.stdout.reconfigure(line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..")
env = os.environ.get
BORE = float(env("BORE", 34.1)); CLR = float(env("CLR", 0.4)); HOLE = 10.9
XC, YC, ZC, LEN, YH = 124.5, 1.2, 21.0 + float(os.environ.get("SEAT_PLATE_T", 4.0)), 42.0, 1.2 - 35.0
ZB = -48.0; BT = 8.0                        # fixture base top / base thickness (tube underside is z=-40)
Y0, Y1 = -62.0, 52.0                        # base plate y extent
pcs = Part.Shape(); pcs.importBrep(os.path.join(HERE, "pieces.brep"))
P = pcs.Solids; print("pieces", len(P))
ccs = Part.Shape(); ccs.importBrep(os.path.join(HERE, "pieces_clr.brep")); cut = ccs.Solids      # cutters already grown by FIX_CLR in build_box_bracket.py
for c in cut: print(" offset valid", c.isValid(), "vol %.0f" % c.Volume)
def box(x0, x1, y0, y1, z0, z1): return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))
def zmin_in(x0, x1):
    sh = pcs.common(box(x0, x1, -100, 100, -100, 100)); return sh.BoundBox.ZMin

SECT = {"left": (-152, -50), "centre": (-50, 50), "right": (50, 152)}
def yext(x0, x1):
    bb = pcs.common(box(x0, x1, -100, 100, -100, 100)).BoundBox; return max(Y0, bb.YMin - 8), min(Y1, bb.YMax + 8)
blocks = []      # (x0, x1, ztop, y0, y1)
for s in (-1, 1):
    a, b = sorted((s * 55, s * 70)); blocks.append((a, b, -20.0) + yext(a, b))                      # seat tube side cradles
    x0, x1 = sorted((s * 96, s * 106)); blocks.append((x0, x1, zmin_in(x0, x1) + 14) + yext(x0, x1))     # knee cradle
def build(name, xa, xb):
    parts = [box(xa, xb, Y0, Y1, ZB - BT, ZB)]
    for (x0, x1, zt, ya, yb) in blocks:
        if x0 >= xa and x1 <= xb: parts.append(box(x0, x1, ya, yb, ZB, zt))
    for s in (-1, 1):                                                                       # cylinder uprights
        xc = s * XC
        if xa <= xc <= xb:
            UT = 10.0                                                                       # upright thickness
            for yy in (YC - LEN / 2 - 0.3 - UT, YC + LEN / 2 + 0.3): parts.append(box(xc - 20, xc + 20, yy, yy + UT, ZB, ZC + 4))
            parts.append(box(xc - 18, xc + 18, YC - LEN / 2 - 0.4, YC + LEN / 2 + 0.4, ZB, ZC - 6))      # saddle: printed cradle for the cylinder, replaces the bore stubs (no overhangs)
            for yo, yf in ((YC - LEN / 2 - 0.3 - UT, Y0 + 6), (YC + LEN / 2 + 0.3 + UT, Y1 - 6)):   # triangular gussets behind each upright
                pg = [V(xc - 5, yo, ZB), V(xc - 5, yf, ZB), V(xc - 5, yo, ZC), V(xc - 5, yo, ZB)]
                parts.append(Part.Face(Part.makePolygon(pg)).extrude(V(10, 0, 0)))
    body = parts[0]
    for p in parts[1:]: body = body.fuse(p)
    for c in cut:                                                                            # cradles conform to the parts
        for dz in range(0, 100, 3):                                                          # ...and are swept upwards so no fixture material is left floating above a part (no overhangs)
            cc = c.copy(); cc.translate(V(0, 0, dz)); body = body.cut(cc)
    if xa <= 0 <= xb:                                                                       # seat-hole locating boss + pin
        if env("CENTRE_BOSS", "0") == "1": body = body.fuse(Part.makeCylinder(11, -40 - ZB, V(0, YH, ZB)))      # optional support boss under the seat tube; off by default: the seat tube floats between the two end towers
        if os.environ.get("HOLE_BOTH", "0") == "1" or os.environ.get("PROFILE", "channel") == "box": body = body.fuse(Part.makeCylinder((HOLE - 0.5) / 2, 6 - ZB, V(0, YH, ZB)))      # locating pin only where the hole goes through both faces (open channel: no bottom hole, the cradles locate)
    for xd, d in ((xa, 1), (xb, -1)):                                                       # horizontal 5.2 mm dowel sockets in the joint faces
        if (name == "left" and d == 1) or (name == "right" and d == -1): continue
        for yd in (-40.0, 15.0):
            body = body.cut(Part.makeCylinder(2.1, 14, V(xd, yd, ZB - BT / 2), V(d, 0, 0)))
    return body.common(box(xa, xb, Y0 - 1, Y1 + 1, ZB - BT - 1, 100))
doc = App.newDocument("Fixture"); allp = []
for nm, (xa, xb) in SECT.items():
    sh = build(nm, xa, xb); allp.append(sh)
    o = doc.addObject("Part::Feature", "fixture_" + nm); o.Shape = sh
    bb = sh.BoundBox; print(nm, "solids", len(sh.Solids), "valid", sh.isValid(), "size %.0f x %.0f x %.0f" % (bb.XLength, bb.YLength, bb.ZLength), "vol %.0f cm3" % (sh.Volume / 1000))
    Part.export([o], os.path.join(OUT, f"fixture_{nm}.step"))
    vs, fs = sh.tessellate(0.1)
    with open(os.path.join(OUT, f"fixture_{nm}.stl"), "wb") as fh:
        fh.write(b"fixture".ljust(80, b" ")); fh.write(struct.pack("<I", len(fs)))
        for i, j, k in fs:
            nn = (vs[j] - vs[i]).cross(vs[k] - vs[i])
            if nn.Length > 0: nn.normalize()
            fh.write(struct.pack("<12fH", nn.x, nn.y, nn.z, *vs[i], *vs[j], *vs[k], 0))
fix = allp[0].fuse(allp[1:])
br = Part.read(os.path.join(OUT, "box_bracket.step")); inter = fix.common(br).Volume
print("fixture/part overlap volume %.1f mm3 (sub-mm sliver at the two mitre planes only)" % inter)
asm = doc.addObject("Part::Feature", "assembly_check"); asm.Shape = Part.makeCompound([fix] + P); doc.recompute()
doc.saveAs(os.path.join(OUT, "fixture.FCStd"))
vs, fs = Part.makeCompound(P).tessellate(0.2)
