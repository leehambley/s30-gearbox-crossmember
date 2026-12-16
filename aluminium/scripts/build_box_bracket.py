# Aluminium C-channel bracket (branch alu-channel): 3 mitred pieces of 40x40x3 sharp-cornered channel (top flange = isolator seat face, web on the front (+Y) side, open to the rear) + 2 end cylinders
# made from 35 mm OD x 3 mm wall round tube (bore 29: the poly bushes get turned down to fit). Hole moved SHIFT mm to the rear (-Y).
# env PROFILE=box gives the old closed 40x40x3 box tube (set ROUND_OUT=6 TUBE_OD=39.2 BUSH_BORE=34.1 for the steel design).
# Run: freecadcmd scripts/build_box_bracket.py     env: HOLE_SHIFT=35 HOLE_DIR="(0,-1,0)" STRAIGHT=170 BOX=40 WALL=3 ZC=21
import FreeCAD as App, Part, math, os, sys, struct
from FreeCAD import Vector as V
import numpy as np
sys.stdout.reconfigure(line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..")
env = os.environ.get
B = float(env("BOX", 40)); T = float(env("WALL", 3)); SHIFT = float(env("HOLE_SHIFT", 35)); DIR = eval(env("HOLE_DIR", "(0,-1,0)"))
XS = float(env("STRAIGHT", 170)) / 2
PROFILE = env("PROFILE", "channel"); TUBE_OD = float(env("TUBE_OD", 35.0))
BUSH_BORE = float(env("BUSH_BORE", 29.0)); SLEEVE_ID = float(env("SLEEVE_ID", 12.9)); SLEEVE_OD = float(env("SLEEVE_OD", 16.0))   # poly bush bore (owner); sleeve ID 12.9 from the S30-Chassis-Bushings model (owner measured 12.65 earlier), sleeve OD 16
XC, YC, ZC, R_OUT, LEN = 124.5, 1.2, float(env("ZC", 21.0)), TUBE_OD / 2, float(env("CYL_LEN", 41.0))      # solid end cylinders (41.0: the knee end is 40.6 wide across the cylinder faces, so about 0.2 mm each side is all that is left; was 42), axis // Y
YH = YC + SHIFT * DIR[1]; hb = B / 2        # hole is SHIFT mm rearwards of the cylinder mid-plane (y = YC)
YS = YH - float(env("SEAT_BACK", 5.0)) * (-DIR[1])      # seat-tube centreline: pushed SEAT_BACK mm further to the rear than the bolt hole (y = YH), so the front (web) corner sits well inside the isolator pocket and the free rear edge can be relieved

def box_pts(h0, h1):        # square in (u across, v up); top face at v=0
    return [(-h0, -h1 * 0 + 0), ]
RO = float(env("ROUND_OUT", 0.0))            # outer corner radius of the box tube (~2 x wall); inner radius = RO - T
def rrect(x0, x1, y0, y1, r):                # rounded rectangle in (u,v): list of ("L",p,q) / ("A",p,mid,q) in order
    if r <= 1e-9: return [("L", (x0, y0), (x1, y0)), ("L", (x1, y0), (x1, y1)), ("L", (x1, y1), (x0, y1)), ("L", (x0, y1), (x0, y0))]
    c = r * (1 - math.sqrt(0.5)); e = []
    pts = [((x0 + r, y0), (x1 - r, y0)), ((x1, y0 + r), (x1, y1 - r)), ((x1 - r, y1), (x0 + r, y1)), ((x0, y1 - r), (x0, y0 + r))]
    arcs = [((x1 - r, y0), (x1 - c, y0 + c), (x1, y0 + r)), ((x1, y1 - r), (x1 - c, y1 - c), (x1 - r, y1)), ((x0 + r, y1), (x0 + c, y1 - c), (x0, y1 - r)), ((x0, y0 + r), (x0 + c, y0 + c), (x0 + r, y0))]
    for i in range(4): e.append(("L",) + pts[i]); e.append(("A",) + arcs[i])
    return e
outer = rrect(-hb, hb, -B, 0, RO)
ORIENT = env("ORIENT", "web_front")          # channel orientation: web_front = web on the front (+Y) side, flanges top (seat face) and bottom, open to the rear; web_top = web on top, open underneath
if PROFILE == "box": inner = rrect(-hb + T, hb - T, -B + T, -T, RO - T)
elif ORIENT == "web_front": inner = rrect(-hb - 2.0, hb - T, -B + T, -T, 0.0)      # cavity open through the rear (-u) side
else: inner = rrect(-hb + T, hb - T, -B - 2.0, -T, 0.0)                              # cavity open through the bottom
def prism(p0, p1, ey, ez, solid=False, prof=None):
    def f(edges):
        g = lambda p: V(*(p0 + p[0] * ey + p[1] * ez))
        es = [Part.makeLine(g(e[1]), g(e[2])) if e[0] == "L" else Part.Arc(g(e[1]), g(e[2]), g(e[3])).toShape() for e in edges]
        return Part.Face(Part.Wire(es)).extrude(V(*(p1 - p0)))
    return f(prof or outer) if solid else f(outer).cut(f(inner))
def halfspace(p, n, keep_point):
    n = np.array(n, float); n /= np.linalg.norm(n)
    if np.dot(np.array(keep_point) - p, n) < 0: n = -n
    b = Part.makeBox(800, 800, 400, V(-400, -400, 0)); b.Placement = App.Placement(V(*p), App.Rotation(V(0, 0, 1), V(*n))); return b
refl = lambda v, n: v - 2 * np.dot(v, n) * n

a = np.array([1.0, 0, 0]); ey_a = np.array([0, 1.0, 0]); ez_a = np.array([0, 0, 1.0])
J = np.array([XS, YS, 0.0])
FLOOR = int(env("FLOOR", 0))              # 1 = also trim everything below CLEAR_Z beyond the cylinder inner edge (leaves flat plate-like tabs); owner: no clearance needed below, so off
CLEAR_Z = float(env("CLEAR_Z", 3.5))     # lowest material under the cylinders = where the scanned skirt met them (z=0 is the seat face)
def frames_for(E):
    Lb = np.linalg.norm(E - J); b = (E - J) / Lb; n = (a + b) / np.linalg.norm(a + b)
    return Lb, b, n, refl(ey_a, n), refl(ez_a, n)
def end_extent(E):
    Lb, b, n, ey, ez = frames_for(E)
    P = np.array([E + u * ey + v * ez for u, v in ((-hb, 0), (hb, 0), (hb, -B), (-hb, -B))]); return P[:, 2].min(), P[:, 1].min(), P[:, 1].max()
E = np.array([XC - 8.0, YC, 30.0])
for _ in range(6):                          # raise the end until its underside sits at CLEAR_Z, keep it inside the front/rear plates
    lo, hi = 0.0, 80.0
    for _ in range(50):
        E[2] = 0.5 * (lo + hi)
        if end_extent(E)[0] < CLEAR_Z: lo = E[2]
        else: hi = E[2]
    zmin, y0, y1 = end_extent(E); E[1] += YC - 0.5 * (y0 + y1)
Lb, b, n, ey_b, ez_b = frames_for(E)
print("knee end: top-centre z %.1f, underside z %.1f, y span %.1f..%.1f (plates at %.1f..%.1f)" % (E[2], end_extent(E)[0], end_extent(E)[1], end_extent(E)[2], YC - LEN / 2, YC + LEN / 2))
Jm = np.array([-XS, YS, 0.0]); nL = np.array([-n[0], n[1], n[2]])
centre = prism(np.array([-XS - 60, YS, 0.0]), np.array([XS + 60, YS, 0.0]), ey_a, ez_a)
centre = centre.common(halfspace(J, n, [0, YS, -20])).common(halfspace(Jm, nL, [0, YS, -20]))
# drainage / access pocket through the BOTTOM wall only, centred on the mounting hole (opposite the nut); stadium slot, full-radius ends (millable)
PL, PW = float(env("POCKET_L", 130)), float(env("POCKET_W", 26))
slot = Part.makeBox(PL - PW, PW, T + 2, V(-(PL - PW) / 2, YH - PW / 2, -B - 1)).fuse([Part.makeCylinder(PW / 2, T + 2, V(sx * (PL - PW) / 2, YH, -B - 1)) for sx in (-1, 1)])
if PROFILE == "box": centre = centre.cut(slot).removeSplitter()      # channel is open underneath: no drain slot
hs_knee = halfspace(J, n, E)
knee_h = prism(J - b * 60, E, ey_b, ez_b).common(hs_knee)                    # hollow knee tube, mitred to the crossmember
knee_s = prism(J - b * 60, E, ey_b, ez_b, solid=True).common(hs_knee)        # its outer envelope (fixture cradles)
# round access clearance coaxial with each bore, outside both end faces (bolt / sleeve / tool)
ACC_R, ACC_D = float(env("ACC_R", 34)), float(env("ACC_D", 70))
def cleared(sh, r=0.0, g=0.0):
    return sh.cut(Part.makeCylinder(ACC_R + r, ACC_D, V(XC, YC + LEN / 2 + g, ZC), V(0, 1, 0))).cut(Part.makeCylinder(ACC_R + r, ACC_D, V(XC, YC - LEN / 2 - g - ACC_D, ZC), V(0, 1, 0)))
cylOD0 = Part.makeCylinder(R_OUT, LEN, V(XC, YC - LEN / 2, ZC), V(0, 1, 0))
knee = cleared(knee_h).cut(cylOD0).removeSplitter()                         # cut out around the cylinder, then clearanced
_sol = sorted(knee.Solids, key=lambda s: -s.Volume)
if len(_sol) > 1:                                                              # channel: a loose flange fragment beyond the cylinder is offcut, not part of the knee
    print("knee: dropping %d loose fragment(s), %s mm3" % (len(_sol) - 1, ", ".join("%.0f" % s.Volume for s in _sol[1:]))); knee = _sol[0]
# trim everything that sticks out beyond the end cylinder's outer tangent (x > XC + R_OUT): flange wings that hold nothing and could foul the body
KNEE_XTRIM = float(env("KNEE_XTRIM", XC + R_OUT - 6.0))
if PROFILE == "channel" and KNEE_XTRIM < 1e3:
    _v0 = knee.Volume; knee = knee.cut(Part.makeBox(100, 400, 400, V(KNEE_XTRIM, -200, -200))).removeSplitter(); print("knee: trimmed %.0f mm3 beyond x = %.1f" % (_v0 - knee.Volume, KNEE_XTRIM))
KNEE_ZTOP = float(env("KNEE_ZTOP", 1e3))      # flange tips running tangent to the cylinder top are feathers: trim the knee at this height
KNEE_ZBOT = float(env("KNEE_ZBOT", 1e3))
if PROFILE == "channel" and KNEE_ZTOP < 1e3:
    _v0 = knee.Volume; knee = knee.cut(Part.makeBox(400, 400, 100, V(-200, -200, KNEE_ZTOP))).removeSplitter(); print("knee: trimmed %.0f mm3 above z = %.1f" % (_v0 - knee.Volume, KNEE_ZTOP))
# drop material that is far from the load path: the convex hull of the mitre face and the cylinder weld faces, grown by KNEE_HULL mm, is kept; flange wings outside it carry nothing
KNEE_HULL = float(env("KNEE_HULL", 6.0)); HULL_ZMAX = float(env("KNEE_HULL_ZMAX", -100.0))      # default off: with the raised knee end it only removed ~100 mm3 and left a saw-tooth outline; set ZC - R_OUT to bring it back      # hull trim only applies below HULL_ZMAX (under the cylinder): above it the same cut thins the neck (+6 mm: end section down to ~40-140 mm2)
if PROFILE == "channel" and KNEE_HULL > 0:
    from scipy.spatial import ConvexHull
    hp = []
    for f in knee.Faces:
        sn = f.Surface.__class__.__name__
        if sn == "Plane" and abs(abs(f.normalAt(0, 0).dot(V(*n))) - 1) < 0.01: hp += [list(v_.Point) for v_ in f.Vertexes]
        if sn == "Cylinder" and abs(f.Surface.Radius - R_OUT) < 0.05: hp += [list(v_) for v_ in f.tessellate(1.0)[0]]
    hh = ConvexHull(np.array(hp)); kept = knee
    for e_ in np.unique(np.round(hh.equations, 4), axis=0):
        nv = V(float(e_[0]), float(e_[1]), float(e_[2])); bx_ = Part.makeBox(600, 600, 600, V(-300, -300, -600)); bx_.Placement = App.Placement(nv * (-float(e_[3]) + KNEE_HULL), App.Rotation(V(0, 0, 1), nv)); kept = kept.common(bx_)
    waste = knee.cut(kept).common(Part.makeBox(1000, 1000, 1000, V(-500, -500, HULL_ZMAX - 1000)))
    print("knee: load-path hull trim (+%.1f mm, below z = %.1f) removes %.0f mm3 (%.0f %% of the knee)" % (KNEE_HULL, HULL_ZMAX, waste.Volume, 100 * waste.Volume / knee.Volume))
    knee = knee.cut(waste).removeSplitter(); _s = sorted(knee.Solids, key=lambda s_: -s_.Volume); knee = _s[0]
# clip sharp flange tips (face-corner angle below TIP_ANG deg): a plane TIP_CUT mm in along the bisector removes the feather tip (curls under the torch, dents easily)
TIP_ANG, TIP_CUT = float(env("TIP_ANG", 12)), float(env("TIP_CUT", 6.0))      # only true feather tips (<12 deg): clipping milder corners leaves triangular notches
def clip_tips(sh):
    pts = []
    for f in sh.Faces:
        for w in f.Wires:
            es = w.OrderedEdges
            for i, e in enumerate(es):
                e2 = es[(i + 1) % len(es)]
                v1 = [v.Point for v in e.Vertexes]; v2 = [v.Point for v in e2.Vertexes]
                sh_ = [q for q in v1 if any((q - r_).Length < 1e-6 for r_ in v2)]
                if not sh_: continue
                q = sh_[0]
                def away(ed):
                    st = (ed.Vertexes[0].Point - q).Length < 1e-6
                    u = ed.tangentAt(ed.getParameterByLength(0.0 if st else ed.Length)); return u if st else -u
                a1, a2 = away(e), away(e2); ang = math.degrees(math.acos(max(-1, min(1, a1.dot(a2)))))
                if 0.5 < ang < TIP_ANG and not any((q - r_[0]).Length < 0.5 for r_ in pts): pts.append((q, (a1 + a2) / (a1 + a2).Length, ang))
    for q, bis, ang in pts:
        dd = min(float(env("TIP_MAX", 20.0)), max(TIP_CUT, 1.25 / math.tan(math.radians(ang) / 2)))       # clip deep enough to leave a flat at least ~2.5 mm wide
        lat = dd * math.tan(math.radians(ang) / 2) + 3.0
        print("knee: clipping %.1f deg tip at (%.1f, %.1f, %.1f), %.1f mm in" % (ang, q.x, q.y, q.z, dd))
        cutter = Part.makeBox(2 * lat, 2 * lat, dd + 2, V(-lat, -lat, -dd - 2)); cutter.Placement = App.Placement(q + bis * dd, App.Rotation(V(0, 0, 1), bis))
        sh = sh.cut(cutter)
    return sh.removeSplitter() if pts else sh
if PROFILE == "channel" and TIP_CUT > 0:
    for _pass in range(int(env("TIP_PASSES", 1))): knee = clip_tips(knee)
_sol = sorted(knee.Solids, key=lambda s: -s.Volume); knee = _sol[0]
# second tip pass, on the knee as it is left once the end cylinder is taken out of it: the spikes at the cylinder (flange tips running tangent to it, and the corners the x-trim makes) only exist there.
# Each tip is removed with a thin cutter in the plane of its own flange (a strip across the tip, +-4 mm through the plate), so nothing behind it is carved (the old box cutter left triangular notches).
TIP2_ANG, TIP2_MIN = float(env("TIP2_ANG", 27.0)), float(env("TIP2_MIN", 3.0))
def clip_tips_cyl(sh):
    probe = sh.cut(Part.makeCylinder(R_OUT, LEN, V(XC, YC - LEN / 2, ZC), V(0, 1, 0)))
    done = []
    for f in probe.Faces:
        if f.Surface.__class__.__name__ != "Plane": continue
        nf = f.normalAt(0, 0); nf = nf / nf.Length
        for w in f.Wires:
            es = w.OrderedEdges
            for i, e in enumerate(es):
                e2 = es[(i + 1) % len(es)]; v1 = [v.Point for v in e.Vertexes]; v2 = [v.Point for v in e2.Vertexes]
                sh_ = [q for q in v1 if any((q - r_).Length < 1e-6 for r_ in v2)]
                if not sh_: continue
                q = sh_[0]
                if q.x < XC - 30 or q.x > XC + 30 or abs(q.z - ZC) > 70 or q.y < -60: continue          # near the cylinder end only
                def away(ed):
                    st = (ed.Vertexes[0].Point - q).Length < 1e-6
                    u = ed.tangentAt(ed.getParameterByLength(0.0 if st else ed.Length)); return u if st else -u
                a1, a2 = away(e), away(e2); ang = math.degrees(math.acos(max(-1, min(1, a1.dot(a2)))))
                if not (0.5 < ang < TIP2_ANG) or any((q - r_[0]).Length < 0.5 for r_ in done): continue
                if min(e.Length, e2.Length) < 3.0 or max(e.Length, e2.Length) > 30.0: continue          # only small spikes: a 1 mm stub is a face sliver, a long edge is a real flange corner
                bis = (a1 + a2); bis = bis / bis.Length; perp = nf.cross(bis); perp = perp / perp.Length
                dd = min(float(env("TIP_MAX", 8.0)), max(TIP2_MIN, 1.25 / math.tan(math.radians(ang) / 2))); wd = dd * math.tan(math.radians(ang) / 2) + 0.3
                P = [q - bis * 1.0 - perp * (wd + 1.0), q - bis * 1.0 + perp * (wd + 1.0), q + bis * dd + perp * wd, q + bis * dd - perp * wd]
                cut = Part.Face(Part.makePolygon(P + [P[0]])).extrude(nf * 8.0)
                cut.translate(nf * -4.0)
                done.append((q, ang)); sh = sh.cut(cut)
                print("knee: cylinder tip %.1f deg at (%.1f, %.1f, %.1f) clipped %.1f mm" % (ang, q.x, q.y, q.z, dd))
    return sh.removeSplitter() if done else sh
if PROFILE == "channel" and env("TIP2", "1") == "1":
    knee = clip_tips_cyl(knee); _sol = sorted(knee.Solids, key=lambda s: -s.Volume); knee = _sol[0]
kneeL = knee.mirror(V(0, 0, 0), V(1, 0, 0))
cyl = [Part.makeCylinder(R_OUT, LEN, V(s * XC, YC - LEN / 2, ZC), V(0, 1, 0)) for s in (+1, -1)]
body = centre.fuse([knee, kneeL] + cyl).removeSplitter()
# separate solid (un-hollowed) pieces for the welding fixture
cen_o = prism(np.array([-XS - 60, YS, 0.0]), np.array([XS + 60, YS, 0.0]), ey_a, ez_a, solid=True).common(halfspace(J, n, [0, YS, -20])).common(halfspace(Jm, nL, [0, YS, -20]))
kn_o = cleared(knee_s); kn_oL = kn_o.mirror(V(0, 0, 0), V(1, 0, 0))
Part.makeCompound([cen_o, kn_o, kn_oL, cyl[0], cyl[1]]).exportBrep(os.path.join(HERE, "pieces.brep"))
# clearance-enlarged solids (fixture cradle cutters): same construction with the section / cylinders grown by FIX_CLR
CV = float(env("FIX_CLR", 0.4)); outer_c = rrect(-hb - CV, hb + CV, -B - CV, CV, RO + CV)
cen_c = prism(np.array([-XS - 60, YS, 0.0]), np.array([XS + 60, YS, 0.0]), ey_a, ez_a, solid=True, prof=outer_c).common(halfspace(J, n, [0, YS, -20])).common(halfspace(Jm, nL, [0, YS, -20]))
kn_c = cleared(prism(J - b * 60, E, ey_b, ez_b, solid=True, prof=outer_c).common(hs_knee), CV, CV)
kn_cL = kn_c.mirror(V(0, 0, 0), V(1, 0, 0))
cyl_c = [Part.makeCylinder(R_OUT + CV, LEN + 2 * CV, V(sg * XC, YC - LEN / 2 - CV, ZC), V(0, 1, 0)) for sg in (+1, -1)]
Part.makeCompound([cen_c, kn_c, kn_cL, cyl_c[0], cyl_c[1]]).exportBrep(os.path.join(HERE, "pieces_clr.brep"))
# mounting hole: through the top (seat) flange only when the profile is the open channel (the nut and bolt go in from the open rear); through both faces for the box tube
HOLE_CUT = Part.makeCylinder(5.45, B + 10, V(0, YH, -B - 5)) if (PROFILE == "box" or env("HOLE_BOTH", "0") == "1") else Part.makeCylinder(5.45, T + 5, V(0, YH, -T - 0.0))
# isolator relief: the isolator pocket (scan: 43.2 wide, crowned roof dropping 1.1 / 1.7 / 3.3 / 4.5 mm at 14 / 17 / 19 / 20 mm from its centre) is centred on the bolt hole (y = YH).
# Cut the top flange below the pocket roof (profile = scan drop - 0.7 + 0.3 clearance) at the web-side corner and remove the flange behind y_rel = REL_REAR, over |x| < REL_L.
REL_L, REL_REAR = float(env("REL_L", 75.0)), float(env("REL_REAR", -17.0))
DROP = [(12.0, 0.7), (14.0, 1.1), (15.0, 1.4), (16.0, 1.7), (17.0, 2.1), (18.0, 2.6), (19.0, 3.3), (20.0, 4.5), (21.0, 6.2)]      # |y_rel| : roof drop below the apex (from the scan)
def zcut(d):            # lowest allowed flange-top height at distance d from the isolator centre
    for (d0, z0), (d1, z1) in zip(DROP, DROP[1:]):
        if d0 <= d <= d1: return -((z0 + (z1 - z0) * (d - d0) / (d1 - d0)) - 0.7) - 0.3
    return -0.3 if d < 12 else -6.0
def relief_solid():
    sy = -DIR[1]; ys = lambda r: YH + sy * (-r) if False else YH + r          # y of relative position r (+r toward +Y, the web side)
    top = 6.0
    pf = [(ys(12.0 - 0.01), top)] + [(ys(d), zcut(d)) for d in (12.0, 14.0, 15.0, 16.0, 17.0)] + [(ys(17.0), -T), (ys(30.0), -T), (ys(30.0), top)]       # web-side corner relief, flange top follows the pocket roof
    pr = [(ys(-12.0), top)] + [(ys(-d), zcut(d)) for d in (12.0, 14.0, 15.0, 16.0)] + [(ys(REL_REAR), zcut(-REL_REAR)), (ys(REL_REAR), -T), (ys(-40.0), -T), (ys(-40.0), top)]    # free rear edge: flange removed behind REL_REAR
    out = None
    for pts in (pf, pr):
        w = Part.makePolygon([V(-REL_L, y, z) for y, z in pts] + [V(-REL_L, pts[0][0], pts[0][1])]); f = Part.Face(w).extrude(V(2 * REL_L, 0, 0))
        out = f if out is None else out.fuse(f)
    return out
RELIEF = relief_solid() if PROFILE == "channel" and env("RELIEF", "1") == "1" else None
final = body.cut(HOLE_CUT)
if RELIEF is not None: final = final.cut(RELIEF)
final = final.removeSplitter()   # 10.9 mm through both faces
for sg in (+1, -1):                                              # bush bore through each end cylinder, front to rear
    final = final.cut(Part.makeCylinder(BUSH_BORE / 2, LEN + 40, V(sg * XC, YC - LEN / 2 - 20, ZC), V(0, 1, 0)))
final = final.removeSplitter()
print("solids", len(final.Solids), "valid", final.isValid(), "faces", len(final.Faces), "%s %.2f kg" % ("steel" if PROFILE == "box" else "aluminium", final.Volume * (7.85e-6 if PROFILE == "box" else 2.70e-6)))

# ---- cut list (lengths along each outer corner edge; mitre planes are compound: top-face and side-face angles off square)
def s_at(t, ey, ez, u, v): return -(u * np.dot(ey, n) + v * np.dot(ez, n)) / np.dot(t, n)
corners = [("top outer edge, +u side", hb, 0), ("top outer edge, -u side", -hb, 0), ("bottom, +u side", hb, -B), ("bottom, -u side", -hb, -B)]
print("mitre normal", n.round(3), "| turn angle %.1f deg (plan %.1f, rise %.1f)" % (math.degrees(math.acos(np.dot(a, b))), math.degrees(math.atan2(b[1], b[0])), math.degrees(math.asin(b[2]))))
print("CENTRE tube (both ends mitred): cut angle off square: top-face %.1f deg, side-face %.1f deg" % (math.degrees(math.atan2(n[1], n[0])), math.degrees(math.atan2(n[2], n[0]))))
for nm, u, v in corners: print("   %-26s length %.1f" % (nm, 2 * (XS + s_at(a, ey_a, ez_a, u, v))))
print("KNEE tube x2 (one end mitred, other end square to the cylinder): mitre cut top-face %.1f deg, side-face %.1f deg" % (math.degrees(math.atan2(np.dot(n, ey_b), np.dot(n, b))), math.degrees(math.atan2(np.dot(n, ez_b), np.dot(n, b)))))
for nm, u, v in corners: print("   %-26s length %.1f" % (nm, Lb - s_at(b, ey_b, ez_b, u, v)))

doc = App.newDocument("BoxBracket"); o = doc.addObject("Part::Feature", "Bracket_box%d" % B); o.Shape = final; doc.recompute()
import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)))); import tpu_bush
tb, TH, TS = tpu_bush.half(LEN, BUSH_BORE, SLEEVE_OD); SLEEVE_LEN = tpu_bush.SLEEVE_L
for sg, nm in ((+1, "R"), (-1, "L")):                           # TPU bush halves + steel sleeve stand-ins (rendering only)
    bush = Part.makeCompound([tpu_bush.place(tb, TH, LEN, sg, YC, XC, ZC, False), tpu_bush.place(tb, TH, LEN, sg, YC, XC, ZC, True)])
    slv = Part.makeCylinder(SLEEVE_OD / 2, SLEEVE_LEN, V(sg * XC, YC - SLEEVE_LEN / 2, ZC), V(0, 1, 0)).cut(Part.makeCylinder(SLEEVE_ID / 2, SLEEVE_LEN + 2, V(sg * XC, YC - SLEEVE_LEN / 2 - 1, ZC), V(0, 1, 0)))
    doc.addObject("Part::Feature", "PolyBush_" + nm).Shape = bush; doc.addObject("Part::Feature", "Sleeve_" + nm).Shape = slv
    if nm == "R": bushes = [bush, slv]
    else: bushes += [bush, slv]
Part.makeCompound(bushes).exportStl(os.path.join(OUT, "bush_standins.stl"))
# ---------------- separate parts (for cutting stock + CAM) ----------------
os.makedirs(os.path.join(OUT, "parts"), exist_ok=True)
x0t = XC - R_OUT
def trimbox(sg): return Part.makeBox(60, 200, 100, V(x0t if sg > 0 else -x0t - 60, -100, (CLEAR_Z if FLOOR else -2000) - 100))
cylOD = {+1: Part.makeCylinder(R_OUT, LEN, V(XC, YC - LEN / 2, ZC), V(0, 1, 0)), -1: Part.makeCylinder(R_OUT, LEN, V(-XC, YC - LEN / 2, ZC), V(0, 1, 0))}
P_ = {}
P_["seat_tube"] = (centre.cut(HOLE_CUT).cut(RELIEF) if RELIEF is not None else centre.cut(HOLE_CUT)).removeSplitter()
for sg, nm in ((+1, "R"), (-1, "L")):
    boreL = Part.makeCylinder(BUSH_BORE / 2, LEN + 40, V(sg * XC, YC - LEN / 2 - 20, ZC), V(0, 1, 0))      # bore line kept clear beyond the faces too (bolt / plates)
    kn = (knee if sg > 0 else kneeL).cut(cylOD[sg]).cut(boreL).removeSplitter()
    P_["knee_tube_" + nm] = kn
    P_["bush_cylinder_" + nm] = cylOD[sg].cut(Part.makeCylinder(BUSH_BORE / 2, LEN + 40, V(sg * XC, YC - LEN / 2 - 20, ZC), V(0, 1, 0))).removeSplitter()
# ---- internal splice blocks (channel only): at each mitre a pair of blocks slides into the U cavity of the seat tube and of the knee, each SPLICE_L mm deep from the mitre plane (parallel
# end cuts), tacked/plug-welded through the flanges and web. Hollow sleeve of wall SPLICE_WALL (0 = solid). The knee-side block is the mirror image of the seat-side block across the mitre plane.
S_ = {}
if PROFILE == "channel":
    SPL_L = float(env("SPLICE_L", 30.0)); SPL_W = float(env("SPLICE_WALL", 3.0)); SPL_C = 0.1
    if ORIENT == "web_front": u0, u1, v0, v1 = -hb + 0.2, hb - T - SPL_C, -B + T + SPL_C, -T - SPL_C
    else: u0, u1, v0, v1 = -hb + T + SPL_C, hb - T - SPL_C, -B + 0.2, -T - SPL_C
    def sleeve(p0, p1, ey, ez):
        o = prism(p0, p1, ey, ez, solid=True, prof=rrect(u0, u1, v0, v1, 0.0))
        return o.cut(prism(p0, p1, ey, ez, solid=True, prof=rrect(u0 + SPL_W, u1 - SPL_W, v0 + SPL_W, v1 - SPL_W, 0.0))) if SPL_W > 0 else o
    seat_s = sleeve(np.array([-XS - 60, YS, 0.0]), np.array([XS + 60, YS, 0.0]), ey_a, ez_a)
    knee_s2 = sleeve(J - b * 60, E, ey_b, ez_b)
    A_ = seat_s.common(halfspace(J, n, [0, YS, -20])).common(halfspace(J - n * SPL_L, n, J)).removeSplitter()
    B_ = knee_s2.common(hs_knee).common(halfspace(J + n * SPL_L, n, J)).removeSplitter()
    S_["splice_seat_R"], S_["splice_knee_R"] = A_, B_
    S_["splice_seat_L"], S_["splice_knee_L"] = A_.mirror(V(0, 0, 0), V(1, 0, 0)), B_.mirror(V(0, 0, 0), V(1, 0, 0))
    allc = final
    for k_, s_ in S_.items():
        print("splice %-14s %d solid(s) valid %s vol %.0f mm3 overlap with bracket %.2f mm3" % (k_, len(s_.Solids), s_.isValid(), s_.Volume, s_.common(allc).Volume))
    print("splice total %.0f mm3 = %.2f kg aluminium (wall %.1f, %.0f mm deep per block)" % (sum(s_.Volume for s_ in S_.values()), sum(s_.Volume for s_ in S_.values()) * 2.70e-6, SPL_W, SPL_L))
tot = sum(p.Volume for p in P_.values())
print("parts:", {k: ("%d solid(s), %.0f mm3" % (len(v.Solids), v.Volume)) for k, v in P_.items()})
print("sum of parts %.0f mm3 vs assembly %.0f mm3 (diff %.0f)" % (tot, final.Volume, tot - final.Volume))

ks = list(P_)
for i in range(len(ks)):
    for j in range(i + 1, len(ks)):
        v = P_[ks[i]].common(P_[ks[j]]).Volume
        if v > 1: print("OVERLAP", ks[i], ks[j], "%.0f mm3" % v)
def cam_orient(nm, sh):          # lay each part in a convenient machining orientation, min corner at the origin
    if nm == "seat_tube": R = np.eye(3); o = np.zeros(3)
    elif nm.startswith("knee"):
        sg = 1 if nm.endswith("R") else -1
        bb_ = np.array([sg * b[0], b[1], b[2]]); ezz = np.array([sg * ez_b[0], ez_b[1], ez_b[2]]); eyy = np.cross(ezz, bb_)
        R = np.array([bb_, eyy, ezz]); o = np.array([sg * J[0], J[1], J[2]])
    elif nm.startswith("bush_cylinder"):
        sg = 1 if nm.endswith("R") else -1
        R = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); o = np.array([sg * XC, YC, ZC])     # bore axis (Y) -> +Z, stands on a flat end
    else: R = np.eye(3); o = np.zeros(3)                                                                # caps: already flat
    m = sh.translated(V(*(-o)))
    mat = App.Matrix(R[0, 0], R[0, 1], R[0, 2], 0, R[1, 0], R[1, 1], R[1, 2], 0, R[2, 0], R[2, 1], R[2, 2], 0, 0, 0, 0, 1)
    m = m.transformGeometry(mat) if False else m.transformShape(mat)
    bb = m.BoundBox; return m.translated(V(-bb.XMin, -bb.YMin, -bb.ZMin))
lines = ["part, qty, bounding box in CAM orientation X x Y x Z (mm), suggested stock (+2 mm per side), volume mm3"]
cam = {}
for nm, sh in P_.items():
    cm = cam_orient(nm, sh); cam[nm] = cm; bb = cm.BoundBox
    Part.export([doc_obj for doc_obj in [type("O", (), {})]] , "") if False else None
    tmpdoc = App.newDocument("tmp_" + nm); ob = tmpdoc.addObject("Part::Feature", nm); ob.Shape = cm; Part.export([ob], os.path.join(OUT, "parts", nm + ".step")); App.closeDocument(tmpdoc.Name)
    lines.append("%s, 1, %.1f x %.1f x %.1f, %.0f x %.0f x %.0f, %.0f" % (nm, bb.XLength, bb.YLength, bb.ZLength, bb.XLength + 4, bb.YLength + 4, bb.ZLength + 4, sh.Volume))
for nm, sh in S_.items():
    tmpdoc = App.newDocument("tmp_" + nm); ob = tmpdoc.addObject("Part::Feature", nm); ob.Shape = sh; Part.export([ob], os.path.join(OUT, "parts", nm + ".step")); App.closeDocument(tmpdoc.Name)
    bb = sh.BoundBox; lines.append("%s, 1, %.1f x %.1f x %.1f (assembled position), bar to mill from: %.0f x %.0f, %.0f" % (nm, bb.XLength, bb.YLength, bb.ZLength, 2 * (hb - T) + 0.0 + 6, B - T + 6, sh.Volume))
open(os.path.join(OUT, "parts", "parts_list.txt"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
for nm, sh in S_.items(): doc.addObject("Part::Feature", "Splice_" + nm).Shape = sh
for nm, sh in P_.items():
    doc.addObject("Part::Feature", "Assy_" + nm).Shape = sh
    doc.addObject("Part::Feature", "CAM_" + nm).Shape = cam[nm]
doc.recompute()
doc.saveAs(os.path.join(OUT, "box_bracket.FCStd")); Part.export([o], os.path.join(OUT, "box_bracket.step"))
vs, fs = final.tessellate(0.2)
with open(os.path.join(OUT, "box_bracket.stl"), "wb") as fh:
    fh.write(b"box bracket".ljust(80, b" ")); fh.write(struct.pack("<I", len(fs)))
    for i, j, k in fs:
        nn = (vs[j] - vs[i]).cross(vs[k] - vs[i])
        if nn.Length > 0: nn.normalize()
        fh.write(struct.pack("<12fH", nn.x, nn.y, nn.z, *vs[i], *vs[j], *vs[k], 0))
