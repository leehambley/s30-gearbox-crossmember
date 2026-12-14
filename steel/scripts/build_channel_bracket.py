# C-channel bracket: straight isolator seat + mitred, tapering knees into two SOLID end cylinders. Hole moved SHIFT mm to the rear (-Y).
# Run: freecadcmd scripts/build_channel_bracket.py
# env: HOLE_SHIFT=35  HOLE_DIR="(0,-1,0)"  BRACKET_T=2.6  STRAIGHT=170  WEB=34 (outer web width)  DEPTH=31 (wall depth)
import FreeCAD as App, Part, math, os, sys, struct
from FreeCAD import Vector as V
import numpy as np
sys.stdout.reconfigure(line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..")
env = os.environ.get
T = float(env("BRACKET_T", 2.6)); SHIFT = float(env("HOLE_SHIFT", 35)); DIR = eval(env("HOLE_DIR", "(0,-1,0)"))
XS = float(env("STRAIGHT", 170)) / 2; W = float(env("WEB", 34)); D = float(env("DEPTH", 31)); TAG = env("TAG", "C")
XC, YC, ZC, R_OUT, LEN = 124.5, 1.2, float(env("ZC", 21.0)), 19.6, 42.0       # solid end cylinders, axis // Y
YH = SHIFT * DIR[1]; hw = W / 2

# C profile (u across, v up), scanned/outer face first, web top at v = 0; material on the inside
outer = np.array([(-hw, -D), (-hw, 0), (hw, 0), (hw, -D)], float)
def offset_poly(P, t):
    seg = np.diff(P, axis=0); seg /= np.linalg.norm(seg, axis=1)[:, None]; nrm = np.c_[seg[:, 1], -seg[:, 0]]
    out = [P[0] + nrm[0] * t]
    for i in range(1, len(P) - 1):
        m = nrm[i - 1] + nrm[i]; m /= np.dot(m, nrm[i - 1]); out.append(P[i] + m * t)
    out.append(P[-1] + nrm[-1] * t); return np.array(out)
prof = np.vstack([outer, offset_poly(outer, T)[::-1]])

def prism(p0, p1, ey, ez):
    P = [V(*(p0 + u * ey + v * ez)) for u, v in prof]
    return Part.Face(Part.makePolygon(P + [P[0]])).extrude(V(*(p1 - p0)))
def halfspace(p, n, keep_point):
    n = np.array(n, float); n /= np.linalg.norm(n)
    if np.dot(np.array(keep_point) - p, n) < 0: n = -n
    b = Part.makeBox(800, 800, 400, V(-400, -400, 0)); b.Placement = App.Placement(V(*p), App.Rotation(V(0, 0, 1), V(*n))); return b
refl = lambda v, n: v - 2 * np.dot(v, n) * n

a = np.array([1.0, 0, 0]); ey_a = np.array([0, 1.0, 0]); ez_a = np.array([0, 0, 1.0])
J = np.array([XS, YH, 0.0]); E = np.array([XC - 6.5, YC, 17.0])
b = (E - J) / np.linalg.norm(E - J); n = (a + b) / np.linalg.norm(a + b)
ey_b, ez_b = refl(ey_a, n), refl(ez_a, n)                    # mirror frame => the two profiles coincide on the mitre plane
Jm = np.array([-XS, YH, 0.0]); nL = np.array([-n[0], n[1], n[2]])
centre = prism(np.array([-XS - 30, YH, 0.0]), np.array([XS + 30, YH, 0.0]), ey_a, ez_a)
centre = centre.common(halfspace(J, n, [0, YH, 0])).common(halfspace(Jm, nL, [0, YH, 0]))
knee = prism(J - b * 30, E, ey_b, ez_b).common(halfspace(J, n, E))
# walls taper away to the bare web at the cylinder: plane through the wall bottom at J and the web underside at E
Q1 = J - D * ez_b; Q2 = E - T * ez_b; tn = np.cross(ey_b, Q2 - Q1)
knee = knee.common(halfspace(Q1, tn, J))
kneeL = knee.mirror(V(0, 0, 0), V(1, 0, 0))
cyl = [Part.makeCylinder(R_OUT, LEN, V(s * XC, YC - LEN / 2, ZC), V(0, 1, 0)) for s in (+1, -1)]
body = centre.fuse([knee, kneeL] + cyl).removeSplitter()
for s in (+1, -1):                                             # nothing beyond the cylinder front/rear faces
    x0, x1 = sorted((s * (XC - R_OUT), s * (XC + R_OUT + 5)))
    for y0, y1 in ((YC + LEN / 2, YC + 150), (YC - 150, YC - LEN / 2)):
        body = body.cut(Part.makeBox(x1 - x0, y1 - y0, 300, V(x0, y0, -150)))
final = body.cut(Part.makeCylinder(5.45, T + 12, V(0, YH, -T - 6))).removeSplitter()
print(TAG, "solids", len(final.Solids), "valid", final.isValid(), "faces", len(final.Faces), "vol %.0f" % final.Volume, "steel %.2f kg" % (final.Volume * 7.85e-6),
      "knee plan angle %.0f deg" % math.degrees(math.atan2(E[1] - J[1], E[0] - J[0])))

doc = App.newDocument("ChannelBracket_" + TAG)
o = doc.addObject("Part::Feature", "Bracket_" + TAG); o.Shape = final; doc.recompute()
doc.saveAs(os.path.join(OUT, f"channel_bracket_{TAG}.FCStd")); Part.export([o], os.path.join(OUT, f"channel_bracket_{TAG}.step"))
vs, fs = final.tessellate(0.2)
with open(os.path.join(OUT, f"channel_bracket_{TAG}.stl"), "wb") as fh:
    fh.write(b"channel bracket".ljust(80, b" ")); fh.write(struct.pack("<I", len(fs)))
    for i, j, k in fs:
        nn = (vs[j] - vs[i]).cross(vs[k] - vs[i])
        if nn.Length > 0: nn.normalize()
        fh.write(struct.pack("<12fH", nn.x, nn.y, nn.z, *vs[i], *vs[j], *vs[k], 0))
