# Flags the weak spots of the knee tube and writes highlight STLs to a folder: freecadcmd scripts/analyse_problems.py   (env OUTDIR=...)
import FreeCAD as App, Part, math, os, struct, numpy as np
from FreeCAD import Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, ".."); OUTDIR = os.environ.get("OUTDIR", "/tmp")
d = App.openDocument(os.path.join(R, "box_bracket.FCStd")); g = lambda n: [o for o in d.Objects if o.Name == n][0].Shape
knee, seat, cyl = g("Assy_knee_tube_R"), g("Assy_seat_tube"), g("Assy_bush_cylinder_R")
def stl(sh, name):
    vs, fs = sh.tessellate(0.1)
    with open(os.path.join(OUTDIR, name), "wb") as fh:
        fh.write(b"hl".ljust(80, b" ")); fh.write(struct.pack("<I", len(fs)))
        for a, b_, c in fs:
            nn = (vs[b_] - vs[a]).cross(vs[c] - vs[a])
            if nn.Length > 0: nn.normalize()
            fh.write(struct.pack("<12fH", nn.x, nn.y, nn.z, *vs[a], *vs[b_], *vs[c], 0))
# 1. acute corners: for each face vertex, angle between the two boundary edges leaving it
tips = []
for f in knee.Faces:
    for w in f.Wires:
        es = w.OrderedEdges
        for i, e in enumerate(es):
            e2 = es[(i + 1) % len(es)]
            vt = [v.Point for v in e.Vertexes]; vt2 = [v.Point for v in e2.Vertexes]
            shared = [p for p in vt if any((p - q).Length < 1e-6 for q in vt2)]
            if not shared: continue
            p = shared[0]
            def away(ed):
                u = ed.tangentAt(ed.getParameterByLength(0.0 if (ed.Vertexes[0].Point - p).Length < 1e-6 else ed.Length))
                return u if (ed.Vertexes[0].Point - p).Length < 1e-6 else -u
            a1, a2 = away(e), away(e2)
            ang = math.degrees(math.acos(max(-1, min(1, a1.dot(a2)))))
            if ang < 28 and ang > 0.5: tips.append((round(p.x, 1), round(p.y, 1), round(p.z, 1), round(ang, 1)))
seen = []; 
for tp in tips:
    if not any(abs(tp[0] - s[0]) < 1.5 and abs(tp[1] - s[1]) < 1.5 and abs(tp[2] - s[2]) < 1.5 for s in seen): seen.append(tp)
print("ACUTE corners (x y z angle_deg):", seen)
# 2. cross-section along the knee axis: area vs the full channel (342 mm2)
# knee axis from the builder (run its head up to the knee trims, as build_knee_cam.py does)
src_ = open(os.path.join(HERE, "build_box_bracket.py")).read().split("\n"); i_ = [k_ for k_, l_ in enumerate(src_) if l_.startswith("kneeL = knee.mirror")][0] - 1
ns_ = {"__file__": os.path.join(HERE, "build_box_bracket.py")}; exec(compile("\n".join(src_[:i_ + 1]), "head", "exec"), ns_)
J = V(*[float(x_) for x_ in ns_["J"]]); bb = knee.BoundBox
import re
src = open(os.path.join(HERE, "build_box_bracket.py")).read()
# axis b from the build log values: derive from the knee/cylinder geometry instead
cax = cyl.BoundBox.Center
E = V(*[float(x_) for x_ in ns_["E"]]); b = (E - J); Lb = b.Length; b = b / Lb
full = 40 * 40 - (37 * 34)
weak = []; rows = []
for t in np.arange(-32, Lb + 4, 3.0):
    slab = Part.makeBox(300, 300, 1.0, V(-150, -150, -0.5)); slab.Placement = App.Placement(J + b * t, App.Rotation(V(0, 0, 1), b))
    ar = knee.common(slab).Volume / 1.0; rows.append((t, ar))
    if ar > 5 and ar < 0.55 * full: weak.append(t)
print("section area vs full channel %.0f mm2 (t from the mitre point along the knee axis):" % full)
print("  " + ", ".join("%.0f:%.0f" % (t, a) for t, a in rows))
print("weak (<55%% of full) at t =", weak)
wz = None
for t in weak:
    slab = Part.makeBox(300, 300, 3.0, V(-150, -150, -1.5)); slab.Placement = App.Placement(J + b * t, App.Rotation(V(0, 0, 1), b)); s = knee.common(slab)
    wz = s if wz is None else wz.fuse(s)
if wz is not None: stl(wz.removeSplitter(), "weak_zone.stl")
# 3. contact of the knee with the end cylinder (weld surface)
cf = [f for f in knee.Faces if f.Surface.__class__.__name__ == "Cylinder" and abs(f.Surface.Radius - 17.5) < 0.05]
print("knee-to-cylinder cylindrical faces: n=%d area %.0f mm2, boundary length %.0f mm" % (len(cf), sum(f.Area for f in cf), sum(e.Length for f in cf for e in f.OuterWire.Edges)))
# seat/knee mitre weld line
mt = [f for f in knee.Faces if f.Surface.__class__.__name__ == "Plane" and abs(abs(f.normalAt(0, 0).dot(V(0.889, 0.319, 0.33))) - 1) < 0.01]
print("mitre faces on the knee: n=%d area %.0f mm2" % (len(mt), sum(f.Area for f in mt)))
spikes = Part.makeCompound([Part.makeSphere(2.5, V(*tp[:3])) for tp in seen]); stl(spikes, "tips.stl")
App.closeDocument(d.Name)
