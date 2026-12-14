# Run:  /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd scripts/build_bracket.py
# Builds the gearbox-bracket FreeCAD model from scripts/data.json (sections + hooks fitted to the scan).
# Frame: X = long axis, Z = central-hole axis (up, scanned face up), origin = centre of central hole.
import FreeCAD as App, Part, json, math, os
from FreeCAD import Vector as V
import numpy as np, sys, time
T0=time.time()
sys.stdout.reconfigure(line_buffering=True)

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "scripts"
OUT = os.path.join(HERE, "..")
T = float(os.environ.get("BRACKET_T", 2.6))          # sheet thickness (measured 2.6 mm; a one-sided scan cannot give it)
SHIFT = float(os.environ.get("HOLE_SHIFT", 3.0))     # central-hole move, mm
SHIFT_DIR = eval(os.environ.get("HOLE_DIR", "(0,-1,0)"))   # "back" direction (unit vector, in part frame)

D = json.load(open(os.path.join(HERE, "data.json")))
HOLES = json.load(open(os.path.join(HERE, "holes.json")))
xs = D["stations"]; secs = np.array(D["raw_sections"])        # (stations, pts, [y,z])

def offset_poly(pts, t):
    tan = np.gradient(pts, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]
    nrm = np.c_[-tan[:, 1], tan[:, 0]]                       # left normal = scanned (top) side for y-increasing travel
    return pts - t * nrm

def section_wire(x, pts):
    top = [V(x, y, z) for y, z in pts]
    bot = [V(x, y, z) for y, z in offset_poly(pts, T)]
    c1 = Part.BSplineCurve(); c1.interpolate(top)
    c2 = Part.BSplineCurve(); c2.interpolate(bot[::-1])
    e = [c1.toShape(), Part.makeLine(top[-1], bot[-1]), c2.toShape(), Part.makeLine(bot[0], top[0])]
    return Part.Wire(Part.__sortEdges__(e))

wires = [section_wire(x, p) for x, p in zip(xs, secs)]
main = Part.makeLoft(wires, True, False, False)
# straight lead-ins from the end stations out to the hook seats (overlap so the fuse is one solid)
for w_, sgn in ((wires[0], -1), (wires[-1], 1)):
    main = main.fuse(Part.Face(w_).extrude(V(sgn * 8.0, 0, 0)))
main = main.removeSplitter()
print("main loft valid", main.isValid(), "vol", round(main.Volume), "closed shell", main.isClosed())

def hook_solid(h, phi0, phi1):
    c = V(*h["center"]); a = V(*h["axis"]); u = V(*h["u"]); w = V(*h["w"]); r = h["radius"]
    base = c + a * h["ax0"]
    def pt(rad, ph):
        ph = math.radians(ph); return base + u * (rad * math.cos(ph)) + w * (rad * math.sin(ph))
    pm = 0.5 * (phi0 + phi1)
    ro, ri = r, r - T
    outer = Part.Arc(pt(ro, phi0), pt(ro, pm), pt(ro, phi1)).toShape()
    inner = Part.Arc(pt(ri, phi1), pt(ri, pm), pt(ri, phi0)).toShape()
    w_ = Part.Wire([outer, Part.makeLine(pt(ro, phi1), pt(ri, phi1)), inner, Part.makeLine(pt(ri, phi0), pt(ro, phi0))])
    return Part.Face(w_).extrude(a * (h["ax1"] - h["ax0"]))

# arc spans read from the scan (phi measured from +X toward -Z about the Y-ish axis)
hookA = hook_solid(D["hooks"][0], -182, -25)      # +X end
hookB = hook_solid(D["hooks"][1], -155, 2)        # -X end
print("dist main-hookA",main.distToShape(hookA)[0],"main-hookB",main.distToShape(hookB)[0])
blank = main.fuse([hookA, hookB]).removeSplitter()
print("t",round(time.time()-T0),"blank solids", len(blank.Solids), "valid", blank.isValid(), "vol", round(blank.Volume))

# ---------------- document ----------------
doc = App.newDocument("GearboxBracket")
sp = doc.addObject("Spreadsheet::Sheet", "Params")
rows = [("thickness", T, "sheet thickness (assumed) - used by build_bracket.py"),
        ("central_hole_dia", 2 * D["hole"]["radius"], "fitted from scan"),
        ("hole_shift", SHIFT, "central hole move, mm"),
        ("dir_x", SHIFT_DIR[0], "'back' direction in part frame"),
        ("dir_y", SHIFT_DIR[1], ""), ("dir_z", SHIFT_DIR[2], "")]
for i, (k, v, c) in enumerate(rows, 1):
    sp.set(f"A{i}", k); sp.set(f"B{i}", str(v)); sp.set(f"C{i}", c); sp.setAlias(f"B{i}", k)
doc.recompute()

blk = doc.addObject("Part::Feature", "Blank_NoHoles"); blk.Shape = blank

def cyl(name, centre, normal, r, length):
    c = doc.addObject("Part::Cylinder", name)
    c.Radius = r; c.Height = length
    n = V(*normal); n.normalize()
    rot = App.Rotation(V(0, 0, 1), n)
    c.Placement = App.Placement(V(*centre) - rot.multVec(V(0, 0, length / 2)), rot)
    return c

others = []
for i, h in enumerate(HOLES):
    cx, cy, cz = h["c"]
    if h["cov"] < 255 or h["rms"] > 1.0 or h["n"] < 20: continue
    if abs(cx) < 0.5 and abs(cy) < 0.5 and abs(cz) < 0.5: continue          # central hole handled separately
    others.append(cyl(f"Hole_{i:02d}", h["c"], h["nrm"], h["r"], T + 12))
print("other holes:", len(others))

R_h = D["hole"]["radius"]
c_orig = cyl("Hole_Central_Original", (0, 0, 0), (0, 0, 1), R_h, T + 12)
c_new = cyl("Hole_Central_Moved", (0, 0, 0), (0, 0, 1), R_h, T + 12)
c_new.setExpression("Radius", "Params.central_hole_dia / 2")
c_new.setExpression("Placement.Base.x", "Params.hole_shift * Params.dir_x")
c_new.setExpression("Placement.Base.y", "Params.hole_shift * Params.dir_y")
c_new.setExpression("Placement.Base.z", f"Params.hole_shift * Params.dir_z - {(T+12)/2}")
c_orig.setExpression("Radius", "Params.central_hole_dia / 2")

def write_stl(shape, path, tol=0.3):
    import struct
    vs, fs = shape.tessellate(tol)
    with open(path, "wb") as fh:
        fh.write(b"gearbox bracket".ljust(80, b" ")); fh.write(struct.pack("<I", len(fs)))
        for a, b, c in fs:
            pa, pb, pc = vs[a], vs[b], vs[c]
            n = (pb - pa).cross(pc - pa); n.normalize() if n.Length > 0 else None
            fh.write(struct.pack("<12fH", n.x, n.y, n.z, pa.x, pa.y, pa.z, pb.x, pb.y, pb.z, pc.x, pc.y, pc.z, 0))

def cutter(name, tools):
    f = doc.addObject("Part::MultiFuse", name + "_Tools"); f.Shapes = tools
    cut = doc.addObject("Part::Cut", name); cut.Base = blk; cut.Tool = f
    return cut
orig = cutter("Bracket_Original", others + [c_orig])
mod = cutter("Bracket_Modified", others + [c_new])
doc.recompute()
for o in doc.Objects:
    if o.TypeId == "Part::Cylinder" or o.Name.endswith("_Tools"):
        if o.ViewObject: o.ViewObject.Visibility = False
doc.saveAs(os.path.join(OUT, "gearbox_bracket.FCStd"))

for o, nm in ((orig, "gearbox_bracket_original"), (mod, "gearbox_bracket_modified")):
    s = o.Shape
    print(nm, "solids", len(s.Solids), "valid", s.isValid(), "vol", round(s.Volume), "faces", len(s.Faces))
    print("t",round(time.time()-T0),nm,flush=True)
    Part.export([o], os.path.join(OUT, nm + ".step"))
    print("step done",round(time.time()-T0),flush=True); write_stl(s, os.path.join(OUT, nm + ".stl")); print("stl done",round(time.time()-T0),flush=True)

# deviation of the model's skin from the scan (DEV=1): random scan vertices -> nearest point on the Blank skin
if os.environ.get("DEV"):
    P = np.load(os.path.join(HERE, "scan_sample.npy"))[:500]
    shell = Part.Shell(blank.Faces)
    d = np.array([shell.distToShape(Part.Vertex(*p))[0] for p in P])
    for name, m in (("all", np.ones(len(P), bool)), ("|x|<60 (isolator zone)", np.abs(P[:, 0]) < 60), ("|x|<100 (main body)", np.abs(P[:, 0]) < 100)):
        print("dev %-24s n=%3d mean %.2f median %.2f p90 %.2f max %.2f" % (name, m.sum(), d[m].mean(), np.median(d[m]), np.percentile(d[m], 90), d[m].max()))
