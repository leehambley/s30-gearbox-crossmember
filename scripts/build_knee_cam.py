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

def frame(setup, sx, ytop):
    """global -> machine: bore axis at X0 Y0, Z up = cut direction, Z0 at the top of the blank, then rotated about Z so the tube's top/bottom flats
    (normal ez_b) face the vice jaws (jaws close along machine Y, fixed jaw at +Y)."""
    if setup == 1: R = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); t = np.array([-sx * XC, -ZC, ytop])      # z' = -y + ytop
    else:          R = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); t = np.array([-sx * XC, ZC, -ytop])      # z' =  y - ytop
    ez = np.array([ns["ez_b"][0] * sx, ns["ez_b"][1], ns["ez_b"][2]]); v = R @ ez
    phi = math.pi / 2 - math.atan2(v[1], v[0]); Rz = np.array([[math.cos(phi), -math.sin(phi), 0], [math.sin(phi), math.cos(phi), 0], [0, 0, 1]])
    return Rz @ R, Rz @ t, Rz @ R @ ez, math.degrees(phi)
def xform(sh, setup, sx, ytop):
    R, t, _, _ = frame(setup, sx, ytop)
    m = App.Matrix(R[0, 0], R[0, 1], R[0, 2], t[0], R[1, 0], R[1, 1], R[1, 2], t[1], R[2, 0], R[2, 1], R[2, 2], t[2], 0, 0, 0, 1)
    return sh.copy().transformShape(m)
def cyl(r, y0, y1): return Part.makeCylinder(r, y1 - y0, V(XC, y0, ZC), V(0, 1, 0))

CLR = 0.3; JAW_H = float(env("JAW_H", 38)); JAW_TOP_GAP = 8.0; SWEEP = 1.5
def stl(sh, path):
    vs, fs = sh.tessellate(0.1)
    with open(path, "wb") as fh:
        fh.write(b"cam fixture".ljust(80, b" ")); fh.write(struct.pack("<I", len(fs)))
        for a, b_, c in fs:
            nn = (vs[b_] - vs[a]).cross(vs[c] - vs[a])
            if nn.Length > 0: nn.normalize()
            fh.write(struct.pack("<12fH", nn.x, nn.y, nn.z, *vs[a], *vs[b_], *vs[c], 0))
def jaws(env_m, grown_m, n_t, zfloor):
    """3D-printable vice jaws in the setup frame (jaws close along machine Y, fixed jaw at +Y).
    Fixed jaw A: block against the fixed vice jaw with the tube-shaped pocket cut out (orientation + support), open to the front.
    Moving jaw B: plug that slides into the pocket and clamps the far flat. Both only reach up to z_jt, below the cutter floor."""
    z_jt = zfloor - JAW_TOP_GAP
    sub = env_m.common(Part.makeBox(400, 400, 400, V(-200, -200, z_jt - 400)))
    sb = sub.BoundBox; z_bed = env_m.BoundBox.ZMin - 6.0
    x0, x1 = sb.XMin - 10, sb.XMax + 10; yb, yf = sb.YMax + 10, sb.YMin - 8
    box = Part.makeBox(x1 - x0, yb - yf, z_jt - z_bed, V(x0, yf, z_bed))
    s = -n_t / np.linalg.norm(n_t); L = (yb - yf) / abs(s[1]) + 6
    gcut = grown_m.common(Part.makeBox(400, 400, 400, V(-200, -200, z_jt + 1 - 400)))
    ecut = env_m.common(Part.makeBox(400, 400, 400, V(-200, -200, z_jt + 1 - 400)))
    A = box; A_exact = box; t = 0.0
    while t < L:
        mv = V(*(s * t)); A = A.cut(gcut.translated(mv)); A_exact = A_exact.cut(ecut.translated(mv)); t += SWEEP
    pts = [v.Point for v in env_m.Vertexes]; c_bot = min(np.dot(n_t, [p.x, p.y, p.z]) for p in pts)
    swept = box.cut(A_exact)                                                                   # volume swept by the tube silhouette inside the block
    nn = n_t / np.linalg.norm(n_t)
    half = Part.makeBox(600, 600, 600, V(-300, -300, 0)); half.Placement = App.Placement(V(*(nn * (c_bot - 0.2))), App.Rotation(V(0, 0, 1), V(*(-nn))))
    plug = swept.common(half)
    ff = [f for f in plug.Faces if f.Surface.__class__.__name__ == "Plane" and abs(f.normalAt(0, 0).y + 1) < 1e-3 and abs(f.CenterOfMass.y - yf) < 1e-3]
    B = plug
    for f in ff: B = B.fuse(f.extrude(V(0, -10.0, 0)))
    return A.removeSplitter(), B.removeSplitter(), {"z_jt": z_jt, "z_bed": z_bed, "y_back": yb, "y_front": yf, "B_back": yf - 10.0, "span": yb - (yf - 10.0)}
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
        _, _, n_t, phi = frame(setup, sx, ytop)
        JA, JB, info = jaws(e_m, g_m, n_t, zfloor)
        print("   rotated %.1f deg about Z so the top/bottom flats face the jaws; flat tilt from vertical %.1f deg" % (phi, math.degrees(math.asin(abs(n_t[2])))))
        print("   jaws: z_jt %.1f z_bed %.1f, fixed jaw back y=%.1f, moving jaw back y=%.1f, span %.1f mm" % (info["z_jt"], info["z_bed"], info["y_back"], info["B_back"], info["span"]))
        ab = JA.BoundBox
        print("   G54 relative to the fixed jaw A: Y0 is %.1f mm in front of its back face, X0 is %.1f mm from its left end (seen from the front), Z0 is %.1f mm above the jaw bottom" % (info["y_back"], -ab.XMin, -info["z_bed"]))
        for nm_, jw, rx in (("A_fixed", JA, -90.0), ("B_moving", JB, 90.0)):
            jb = jw.BoundBox
            print("   jaw %s: %d solid(s), valid %s, %.0f x %.0f x %.0f mm, %.0f cm3, overlap with tube %.2f mm3, with cutter above floor %.2f mm3" % (nm_, len(jw.Solids), jw.isValid(), jb.XLength, jb.YLength, jb.ZLength, jw.Volume / 1000, jw.common(e_m).Volume, jw.common(Part.makeCylinder(r_pocket, 300, V(0, 0, zfloor - 0.5))).Volume))
            fxd = App.newDocument("fx_tmp"); fo = fxd.addObject("Part::Feature", nm_); fo.Shape = jw; Part.export([fo], os.path.join(OUT, "jaw_knee_%s_setup%d_%s.step" % (side, setup, nm_))); App.closeDocument(fxd.Name)
            pr = jw.copy(); pr.rotate(V(0, 0, 0), V(1, 0, 0), rx); pr.translate(V(-pr.BoundBox.XMin, -pr.BoundBox.YMin, -pr.BoundBox.ZMin))      # back face (against the vice jaw) flat on the print bed
            stl(pr, os.path.join(OUT, "jaw_knee_%s_setup%d_%s_print.stl" % (side, setup, nm_)))
            print("   print orientation %s: footprint %.0f x %.0f mm, height %.0f mm" % (nm_, pr.BoundBox.XLength, pr.BoundBox.YLength, pr.BoundBox.ZLength))
        print("   jaws overlap each other %.2f mm3, fixed jaw vs moving jaw gap check done" % JA.common(JB).Volume)
        doc = App.newDocument("Knee%s_S%d" % (side, setup))
        mp = doc.addObject("Part::Feature", "Knee_%s_final" % side); mp.Shape = m_final
        doc.addObject("Part::Feature", "JawFixed_%s_setup%d" % (side, setup)).Shape = JA; doc.addObject("Part::Feature", "JawMoving_%s_setup%d" % (side, setup)).Shape = JB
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
