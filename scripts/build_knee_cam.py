# FreeCAD CAM (Path) setup for the two knee tubes: 2 setups each, blank = mitre-sawn 40x40x3 tube (knee_h in build_box_bracket.py).
#   Setup 1: rear (-Y) side up : R34 round clearance pocket down to the rear plate plane (y = YC-21)
#   Setup 2: front (+Y) side up: R19.6 cut-out through the plate zone, breaking into the setup-1 pocket
# Run: freecadcmd scripts/build_knee_cam.py   (after nothing else: it re-derives the blank from build_box_bracket.py's own geometry lines)
import FreeCAD as App, Part, math, os, sys, struct, numpy as np
from FreeCAD import Vector as V
sys.stdout.reconfigure(line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "cam"); os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(HERE, "build_box_bracket.py")).read().split("\n")
i = [k for k, l in enumerate(src) if l.startswith("knee = cleared")][0]
ns = {"__file__": os.path.join(HERE, "build_box_bracket.py")}
exec(compile("\n".join(src[:i + 1]), "build_box_bracket(head)", "exec"), ns)       # geometry only, no file output
XC, YC, ZC, LEN, R_OUT, ACC_R, ACC_D = ns["XC"], ns["YC"], ns["ZC"], ns["LEN"], ns["R_OUT"], ns["ACC_R"], ns["ACC_D"]
knee_h, knee_ref, knee_env = ns["knee_h"], ns["knee"], ns["knee_s"]
env = os.environ.get
TOOL_D = float(env("TOOL_D", 10)); STEP = float(env("STEP_DOWN", 3)); OVER = 1.0
YP0, YP1 = YC - LEN / 2, YC + LEN / 2            # plate planes (y = -19.8 / 22.2)
import Path.Main.Job as PJ, Path.Op.Pocket as PK, Path.Tool.Controller as TC
import Path.Post.Processor as PP

def xform(sh, setup, sx, ytop):
    if setup == 1: R = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); t = np.array([-sx * XC, -ZC, ytop])      # z' = -y + ytop
    else:          R = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); t = np.array([-sx * XC, ZC, -ytop])      # z' =  y - ytop
    m = App.Matrix(R[0, 0], R[0, 1], R[0, 2], t[0], R[1, 0], R[1, 1], R[1, 2], t[1], R[2, 0], R[2, 1], R[2, 2], t[2], 0, 0, 0, 1)
    return sh.transformGeometry(m) if False else sh.copy().transformShape(m)
def cyl(r, y0, y1): return Part.makeCylinder(r, y1 - y0, V(XC, y0, ZC), V(0, 1, 0))

CLR, SLAB_T, MARGIN, BLK_H = 0.3, 12.0, 14.0, float(env("CRADLE_H", 8))
def stl(sh, path):
    vs, fs = sh.tessellate(0.1)
    with open(path, "wb") as fh:
        fh.write(b"cam fixture".ljust(80, b" ")); fh.write(struct.pack("<I", len(fs)))
        for a, b_, c in fs:
            nn = (vs[b_] - vs[a]).cross(vs[c] - vs[a])
            if nn.Length > 0: nn.normalize()
            fh.write(struct.pack("<12fH", nn.x, nn.y, nn.z, *vs[a], *vs[b_], *vs[c], 0))
def overhang_columns(fx, env_m, step=3.0):
    """Count XY columns where fixture material lies ABOVE the workpiece (would trap it: it could not be lowered in)."""
    bb = env_m.BoundBox; n = 0; tot = 0; z0, z1 = bb.ZMin - 60, bb.ZMax + 5
    x = bb.XMin
    while x <= bb.XMax:
        y = bb.YMin
        while y <= bb.YMax:
            ln = Part.makeLine(V(x, y, z0), V(x, y, z1)); e = env_m.common(ln)
            if e.Length > 0.01:
                tot += 1; ezmin = min(v.Z for v in e.Vertexes); f = fx.common(ln)
                if f.Length > 0.01 and max(v.Z for v in f.Vertexes) > ezmin + 0.05: n += 1
            y += step
        x += step
    return n, tot
def col_z(env_m, x, y, z0, z1):
    e = env_m.common(Part.makeLine(V(x, y, z0), V(x, y, z1)))
    return (min(v.Z for v in e.Vertexes), max(v.Z for v in e.Vertexes)) if e.Length > 0.01 and e.Vertexes else None
def cradle(env_m, grown_m, relief, zfloor, r_pocket):
    """Open-top cradle in the setup frame (same WCS as the toolpaths): base slab + saddle blocks in strips across X (each only BLK_H above the
    lowest point of its strip, so it can never trap the tube) + 2 hold-down straps (conformal underside, M6 posts) at the far end + support pillars
    under the tube near the pocket. Returns (fixture, [straps], info)."""
    bb = env_m.BoundBox; zs = bb.ZMin - 8.0                                   # slab top
    z0, z1 = bb.ZMin - 60, bb.ZMax + 5
    slab = Part.makeBox(bb.XLength + 2 * MARGIN + 20, bb.YLength + 2 * MARGIN + 20, SLAB_T, V(bb.XMin - MARGIN - 10, bb.YMin - MARGIN - 10, zs - SLAB_T))
    fx = slab; strips = []; x = bb.XMin + 3.0
    while x < bb.XMax - 6:
        sw = 14.0; part = env_m.common(Part.makeBox(sw, bb.YLength + 40, bb.ZLength + 40, V(x, bb.YMin - 20, bb.ZMin - 20)))
        if part.Volume > 50:
            pb = part.BoundBox; strips.append((x, sw, pb))
            fx = fx.fuse(Part.makeBox(sw, pb.YLength + 16, pb.ZMin + BLK_H - zs, V(x, pb.YMin - 8, zs)))
        x += 24.0
    # support pillars: tube underside near the pocket but well below the cutter floor, spaced >= 24 mm apart, conformal tops (cut by the grown workpiece below)
    cands = []
    for gx in np.arange(bb.XMin, bb.XMax, 3.0):
        for gy in np.arange(bb.YMin, bb.YMax, 3.0):
            zz = col_z(env_m, gx, gy, z0, z1)
            if zz and zz[0] < zfloor - 12 and math.hypot(gx, gy) < 55: cands.append((math.hypot(gx, gy), gx, gy, zz[0]))
    cands.sort(); pill = []
    for d, gx, gy, zu in cands:
        if all(math.hypot(gx - q[1], gy - q[2]) >= 24 for q in pill) and len(pill) < 3 and zu + 5 - zs > 6: pill.append((d, gx, gy, zu))
    for d, gx, gy, zu in pill: fx = fx.fuse(Part.makeCylinder(8.0, zu + 5 - zs, V(gx, gy, zs)))
    # hold-down straps at the two strips furthest from the pocket
    straps = []; cand = []
    def rect_clear(x0_, x1_, y0_, y1_):                                         # strap + posts footprint must stay outside the cutter disc (+2 mm)
        dx = max(x0_, 0, -x1_); dy = max(y0_, 0, -y1_); return math.hypot(dx, dy) > r_pocket + 2.0
    for (sx_, sw, pb) in strips:                                               # bars across the tube along Y, in the X strips
        r_ = (sx_ + 1.0, sx_ + sw - 1.0, pb.YMin - 26.0, pb.YMax + 26.0)
        if rect_clear(*r_): cand.append(("Y", r_, pb.ZMax, pb))
    yy = bb.YMin + 3.0
    while yy < bb.YMax - 6:                                                    # bars along X, in Y strips
        part = env_m.common(Part.makeBox(bb.XLength + 40, 14.0, bb.ZLength + 40, V(bb.XMin - 20, yy, bb.ZMin - 20)))
        if part.Volume > 50:
            pb = part.BoundBox; r_ = (pb.XMin - 26.0, pb.XMax + 26.0, yy + 1.0, yy + 13.0)
            if rect_clear(*r_): cand.append(("X", r_, pb.ZMax, pb))
        yy += 12.0
    cand.sort(key=lambda c: -math.hypot((c[1][0] + c[1][1]) / 2, (c[1][2] + c[1][3]) / 2))
    chosen = []
    def disjoint(r, q): return r[1] + 4 < q[0] or q[1] + 4 < r[0] or r[3] + 4 < q[2] or q[3] + 4 < r[2]    # footprints (incl. posts) at least 4 mm apart
    for c in cand:
        if len(chosen) < 2 and all(disjoint(c[1], q[1]) for q in chosen): chosen.append(c)
    far = []
    for (ori, (x0_, x1_, y0_, y1_), zt, pb) in chosen:
        zb = zt - 5.0
        strap = Part.makeBox(x1_ - x0_, y1_ - y0_, 12.0, V(x0_, y0_, zb)).cut(env_m)
        posts = [(x0_ + (x1_ - x0_) / 2, y0_ + 8.0), (x0_ + (x1_ - x0_) / 2, y1_ - 8.0)] if ori == "Y" else [(x0_ + 8.0, y0_ + (y1_ - y0_) / 2), (x1_ - 8.0, y0_ + (y1_ - y0_) / 2)]
        for (cx_, cy_) in posts:
            ps = (x1_ - x0_, 16.0) if ori == "Y" else (16.0, y1_ - y0_)
            fx = fx.fuse(Part.makeBox(ps[0], ps[1], zb - 0.3 - zs, V(cx_ - ps[0] / 2, cy_ - ps[1] / 2, zs)))      # post, 0.3 below the strap so bolting preloads it
            fx = fx.cut(Part.makeCylinder(2.5, 16.0, V(cx_, cy_, zb - 0.3 - 16.0)))                              # M6 tap drill
            strap = strap.cut(Part.makeCylinder(3.3, 14.0, V(cx_, cy_, zb - 1.0)))                               # M6 clearance
        straps.append(strap); far.append((ori, (x0_ + x1_) / 2, (y0_ + y1_) / 2, x1_ - x0_, y1_ - y0_))
    fx = fx.cut(grown_m)
    for hx in (-1, 1):
        for hy in (-1, 1):                                                     # 4 x clearance holes for M6 T-bolts / toe clamps
            fx = fx.cut(Part.makeCylinder(3.3, SLAB_T + 2, V(bb.Center.x + hx * (bb.XLength / 2 + MARGIN + 5), bb.Center.y + hy * (bb.YLength / 2 + MARGIN + 5), zs - SLAB_T - 1)))
    if relief: fx = fx.cut(relief)
    return fx.removeSplitter(), straps, {"pillars": [(round(q[1], 1), round(q[2], 1)) for q in pill], "straps": [(s[0], round(s[1], 1), round(s[2], 1)) for s in far]}
summary = []
for sx, side in ((+1, "R"), (-1, "L")):
    blank = knee_h if sx > 0 else knee_h.mirror(V(0, 0, 0), V(1, 0, 0))
    mir = lambda s: s if sx > 0 else s.mirror(V(0, 0, 0), V(1, 0, 0))
    inter = blank.cut(mir(cyl(ACC_R, YP0 - ACC_D, YP0)))                         # after setup 1
    final = inter.cut(mir(cyl(R_OUT, YP0, YP1)))                                 # after setup 2
    ref = knee_ref if sx > 0 else knee_ref.mirror(V(0, 0, 0), V(1, 0, 0))
    print(side, "final vs reference knee: vol %.1f vs %.1f, symmetric difference %.2f mm3" % (final.Volume, ref.Volume, final.cut(ref).Volume + ref.cut(final).Volume))
    bb = blank.BoundBox
    for setup in (1, 2):
        ytop = bb.YMin if setup == 1 else bb.YMax
        wp = blank if setup == 1 else inter
        m_blank = xform(wp, setup, sx, ytop); m_final = xform(final, setup, sx, ytop)
        # helper floor discs (z in machine frame): setup 1 floor at y=YP0, setup 2 floor at y=YP0 (+OVER past it: air, breaks into the setup-1 pocket)
        fy = YP0
        zfloor = (-fy + ytop) if setup == 1 else (fy - ytop - (OVER if setup == 2 else 0))
        r_pocket = ACC_R if setup == 1 else R_OUT
        disc = Part.makeCylinder(r_pocket, 5.0, V(0, 0, zfloor - 5.0))                                   # solid helper: its top face is the pocket floor
        topf = [k + 1 for k, f in enumerate(disc.Faces) if abs(f.CenterOfMass.z - zfloor) < 1e-6 and f.Surface.__class__.__name__ == "Plane"][0]
        CV = CLR; hb, B, RO_, hs = ns["hb"], ns["B"], ns["RO"], ns["hs_knee"]
        genv = ns["prism"](ns["J"] - ns["b"] * 60, ns["E"], ns["ey_b"], ns["ez_b"], solid=True, prof=ns["rrect"](-hb - CV, hb + CV, -B - CV, CV, RO_ + CV)).common(hs)
        genv = genv if sx > 0 else genv.mirror(V(0, 0, 0), V(1, 0, 0)); eenv = knee_env if sx > 0 else knee_env.mirror(V(0, 0, 0), V(1, 0, 0))
        if setup == 2:
            eenv = eenv.cut(mir(cyl(ACC_R, YP0 - ACC_D, YP0))); genv = genv.cut(mir(cyl(ACC_R - CV, YP0 - ACC_D - 1, YP0 - CV)))
        e_m, g_m = xform(eenv, setup, sx, ytop), xform(genv, setup, sx, ytop)
        relief = Part.makeCylinder(r_pocket + 2, 200, V(0, 0, zfloor - 1.5))                       # keep the cutter's whole envelope clear of the fixture
        fx, straps, info = cradle(e_m, g_m, relief, zfloor, r_pocket); fb = fx.BoundBox
        print('   support pillars (x,y):', info['pillars'], ' straps (x centre, y from, y to):', info['straps'])
        sdoc = App.newDocument('strap_tmp')
        for k, sp in enumerate(straps, 1):
            so = sdoc.addObject('Part::Feature', 'strap'); so.Shape = sp; Part.export([so], os.path.join(OUT, 'strap_knee_%s_setup%d_%d.step' % (side, setup, k)))
            print('   strap %d: %.0f x %.0f x %.0f mm, valid %s, overlap with workpiece %.2f mm3' % (k, sp.BoundBox.XLength, sp.BoundBox.YLength, sp.BoundBox.ZLength, sp.isValid(), sp.common(e_m).Volume))
        App.closeDocument(sdoc.Name)
        print("   fixture: %d solid(s), valid %s, %.0f x %.0f x %.0f mm, %.0f cm3, overlap with workpiece %.2f mm3, with tool envelope above the pocket floor %.2f mm3" % (len(fx.Solids), fx.isValid(), fb.XLength, fb.YLength, fb.ZLength, fx.Volume / 1000, fx.common(e_m).Volume, fx.common(Part.makeCylinder(r_pocket, 200, V(0, 0, zfloor - 0.5))).Volume))
        Part.export([type("O", (), {})] if False else [], "") if False else None
        fxd = App.newDocument("fx_tmp"); fo = fxd.addObject("Part::Feature", "fixture"); fo.Shape = fx; Part.export([fo], os.path.join(OUT, "fixture_knee_%s_setup%d.step" % (side, setup))); App.closeDocument(fxd.Name)
        stl(fx, os.path.join(OUT, "fixture_knee_%s_setup%d.stl" % (side, setup)))
        oh = overhang_columns(fx, e_m); print("   fixture overhang check: %d of %d workpiece columns have fixture material above the workpiece" % oh)
        doc = App.newDocument("Knee%s_S%d" % (side, setup))
        mp = doc.addObject("Part::Feature", "Knee_%s_final" % side); mp.Shape = m_final
        ff = doc.addObject("Part::Feature", "Fixture_%s_setup%d" % (side, setup)); ff.Shape = fx
        for k, sp in enumerate(straps, 1): doc.addObject("Part::Feature", "Strap%d_%s_setup%d" % (k, side, setup)).Shape = sp
        mb = doc.addObject("Part::Feature", "Blank_%s_setup%d" % (side, setup)); mb.Shape = m_blank
        hp = doc.addObject("Part::Feature", "PocketFloor"); hp.Shape = disc
        job = PJ.Create("Job_%s_S%d" % (side, setup), [mb, hp]); job.Label = "Knee %s - setup %d (%s side up)" % (side, setup, "rear -Y" if setup == 1 else "front +Y")
        tc = job.Tools.Group[0]; tc.Label = "T1 %gmm carbide 3-flute endmill" % TOOL_D; tc.ToolNumber = 1
        tc.Tool.Diameter = "%g mm" % TOOL_D; tc.Tool.Flutes = 3
        tc.SpindleSpeed = 3000; tc.HorizFeed = "500 mm/min"; tc.VertFeed = "120 mm/min"; tc.HorizRapid = "3000 mm/min"; tc.VertRapid = "1500 mm/min"
        stock = job.Stock; stock.ExtXneg = stock.ExtXpos = stock.ExtYneg = stock.ExtYpos = 0; stock.ExtZpos = 0; stock.ExtZneg = 0
        clones = job.Model.Group; floor_clone = [c for c in clones if c.Label.startswith("PocketFloor") or "PocketFloor" in c.Label or c.Name != clones[0].Name][-1]
        op = PK.Create("Pocket_R%g_%s_S%d" % (r_pocket, side, setup), parentJob=job)
        op.Base = [(floor_clone, ["Face%d" % topf])]; op.ToolController = tc
        op.setExpression('StepDown', None); op.StepDown = STEP; op.CutMode = "Climb"; op.ClearingPattern = "Offset"; op.StepOver = 40; op.ExtraOffset = 0
        doc.recompute()
        n = len(op.Path.Commands) if op.Path else 0
        zs = [c.Parameters["Z"] for c in op.Path.Commands if "Z" in c.Parameters] if n else []
        print("  %s setup %d: stock %.1f x %.1f x %.1f, floor z %.2f, op path %d commands, z range %.2f..%.2f" % (side, setup, stock.Shape.BoundBox.XLength, stock.Shape.BoundBox.YLength, stock.Shape.BoundBox.ZLength, zfloor, n, min(zs) if zs else 0, max(zs) if zs else 0))
        summary.append((side, setup, stock.Shape.BoundBox, zfloor, n, min(zs) if zs else 0))
        doc.saveAs(os.path.join(OUT, "knee_%s_setup%d.FCStd" % (side, setup)))
        try:
            post = PP.PostProcessorFactory.get_post_processor(job, "linuxcnc"); res = post.export()
            if res:
                gcode = "".join(g for (_, g) in res); open(os.path.join(OUT, "knee_%s_setup%d.ngc" % (side, setup)), "w").write(gcode); print("   gcode lines", gcode.count("\n"))
        except Exception as e: print("   post failed:", type(e).__name__, str(e)[:100])
