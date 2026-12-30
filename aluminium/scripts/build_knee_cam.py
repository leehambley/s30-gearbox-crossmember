# FreeCAD CAM (Path) for the two knee tubes, everything machined FLAT in a normal vice (3-axis, vertical cutter, no wedges).
# Blank: square-cut 40x40x3 aluminium C-channel (top flange = seat face, web on the front +Y side, open to the rear), approximately to length (mitre end carries STOCK_EXTRA mm of extra length, E end is cut square at length).
# 3 setups per knee: the channel lies along X, each of its 3 walls (top flange, web, bottom flange) is rolled to the top in turn (ROLLS=0,90,180 deg; the open rear side has no wall).
# In each setup the top wall (3 mm) is cut through with Pocket ops over the 2D region it must lose, so every cut is a vertical wall.
#   G54: X0 = E (square) end face, Y0 = tube centreline, Z0 = top of the tube.   Left knee = right knee mirrored in Y.
# Run: freecadcmd scripts/build_knee_cam.py            (the two knee tubes)
#      PART=seat freecadcmd scripts/build_knee_cam.py  (the straight seat tube: square-cut blank, milled mitres, bolt hole, isolator relief; G54 X0 = tube centre / bolt hole, Y0 = centreline, Z0 = top)
import FreeCAD as App, Part, math, os, re, sys, struct, numpy as np
from FreeCAD import Vector as V
sys.stdout.reconfigure(line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get("OUT_DIR") or os.path.join(HERE, "..", "cam"); os.makedirs(OUT, exist_ok=True)      # OUT_DIR: write the jobs and programs somewhere else, e.g. cam/knee_y
src = open(os.path.join(HERE, "build_box_bracket.py")).read().split("\n")
i = [k for k, l in enumerate(src) if l.startswith("kneeL = knee.mirror")][0] - 1                   # run the builder up to (and including) every knee trim / tip clip, so the CAM cuts the final knee
ns = {"__file__": os.path.join(HERE, "build_box_bracket.py")}
PART = os.environ.get("PART", "knee")
exec(compile("\n".join(src[:i + 1]), "build_box_bracket(head)", "exec"), ns)
E, b, ey_b, ez_b, prism, knee_h, knee_ref = ns["E"], ns["b"], ns["ey_b"], ns["ez_b"], ns["prism"], ns["knee_h"], ns["knee"]
Tw, hb, BB = ns["T"], ns["hb"], ns["B"]; B = BB
knee_ref = max(knee_ref.Solids, key=lambda s: s.Volume)                         # same loose-fragment drop as build_box_bracket.py
if PART == "seat":                                                                      # the seat tube: bolt hole and isolator relief come from the builder's lines between the knee code and the exports
    j0 = [k for k, l in enumerate(src) if l.startswith("# mounting hole")][0]; j1 = [k for k, l in enumerate(src) if l.startswith("RELIEF = relief_solid()")][0]
    exec(compile("\n".join(src[j0:j1 + 1]), "build_box_bracket(seat)", "exec"), ns)
    knee_ref = ns["centre"].cut(ns["HOLE_CUT"]); knee_ref = knee_ref.cut(ns["RELIEF"]) if ns["RELIEF"] is not None else knee_ref
    knee_ref = max(knee_ref.removeSplitter().Solids, key=lambda s: s.Volume); YS_ = ns["YS"]
    E = np.array([0.0, YS_, 0.0]); b = ns["ey_a"] * 0 + np.array([1.0, 0, 0]); ey_b = ns["ey_a"]; ez_b = ns["ez_a"]         # machine frame: X0 = tube centre, Y0 = centreline, Z0 = top
env = os.environ.get
TOOL_D = float(env("TOOL_D", 6)); STEP = float(env("STEP_DOWN", 1.75)); FLUTES = int(env("FLUTES", 2)); SPINDLE = int(env("SPINDLE", 8000)); FEED = float(env("FEED", 800)); PLUNGE = float(env("PLUNGE", 250)); STEPOVER = int(env("STEPOVER", 35)); FNAME = lambda s: (("knee_%s" % s) if PART == "knee" else "seat_tube") + ("_long" if LONG else ""); SLOT_MIN = float(env("SLOT_MIN_AREA", 150)); CUT_MODE = env("CUT_MODE", "contour"); MACHINE = env("MACHINE", "VMC 3-axis"); SETUP_PITCH = float(env("SETUP_PITCH", 0))
STOCK_EXTRA = float(env("STOCK_EXTRA", 2.0))
SIM_FILL = int(env("SIM_FILL", 1))                                                      # 1: the simulator stock is the channel WITH its cavity filled (= the printed plug in place); the GL simulator only models the first material layer of a hollow stock, so through-cuts would show the background
LONG = int(env("LONG", 0))                                                              # 1: long tool, 2 setups: web up first, then top flange up where the bottom flange is ALSO cut, through the open top, to full depth (needs ~45 mm of reach)
ROLLS = [int(x) for x in env("ROLLS", "90,0" if LONG else "0,90,180").split(",")]; ROLL_NAMES = {0: "top flange (seat face) up", 90: "web (front, +Y side) up", 180: "bottom flange up", 270: "open side (rear) up"}
if LONG: ROLL_NAMES[0] = "top flange up, bottom flange cut as well through the open top (long tool)"
PROUD = float(env("PROUD", 12.0)); GROW = float(env("GROW", TOOL_D + 0.5)); THRU = Tw + 0.5                                  # floor = THRU below the top face
import Path.Main.Job as PJ, Path.Op.Pocket as PK, Path.Op.Profile as PF, Path.Post.Processor as PP

XSHIFT = float(os.environ.get("XSHIFT", 0))                                              # with ROT=90: slide the part along X by this much after turning it; 20 puts X0 on the bar edge (the bar then spans X 0..40, as in the facing job) instead of the centreline
ROT = int(os.environ.get("ROT", 0))                                                    # 90: turn the part 90 deg CW about Z, so the channel lies along +Y (vice jaws along X) with X0 = centreline, Y0 = the faced end; 0: along -X as before
MIST = int(os.environ.get("MIST", 0)); NO_TC = int(os.environ.get("NO_TC", 0))        # MIST=1: M7 after each M3, M9 before each M5; NO_TC=1: drop M6 T1 / G43 H1 (manual single-tool job)
def frame_matrix(roll_deg):
    """global -> machine: x = b.(p-E), y = ey.(p-E), z = ez.(p-E), then roll about the tube centreline (y=0, z=-B/2) by roll_deg (top face stays z=0)."""
    M = np.array([b, ey_b, ez_b], float); t = -M @ np.array(E, float)
    a = math.radians(roll_deg); c, s = math.cos(a), math.sin(a)
    Rr = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); cz = np.array([0, 0, -BB / 2.0])
    M2 = Rr @ M; t2 = Rr @ (t - cz) + cz
    return App.Matrix(M2[0, 0], M2[0, 1], M2[0, 2], t2[0], M2[1, 0], M2[1, 1], M2[1, 2], t2[1], M2[2, 0], M2[2, 1], M2[2, 2], t2[2], 0, 0, 0, 1)
def tr(sh, roll): return sh.copy().transformShape(frame_matrix(roll))
RZ = App.Matrix(0, -1, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)                       # (x, y, z) -> (y, -x, z): turn 90 deg CW about Z (applied last, after the left knee is mirrored)
def turn90(sh):                                                                         # 90 deg CW about Z through the origin: (x, y) -> (y, -x); height unchanged
    s2 = sh.copy(); s2.rotate(V(0, 0, 0), V(0, 0, 1), -90); s2.translate(V(XSHIFT, 0, 0)); return s2
def stl(sh, path):
    vs, fs = sh.tessellate(0.1)
    with open(path, "wb") as fh:
        fh.write(b"cam".ljust(80, b" ")); fh.write(struct.pack("<I", len(fs)))
        for a_, b_, c_ in fs:
            nn = (vs[b_] - vs[a_]).cross(vs[c_] - vs[a_])
            if nn.Length > 0: nn.normalize()
            fh.write(struct.pack("<12fH", nn.x, nn.y, nn.z, *vs[a_], *vs[b_], *vs[c_], 0))

# blank: square-cut tube from E back past the furthest point of the mitred end
if PART == "seat":
    Lh = knee_ref.BoundBox.XMax + STOCK_EXTRA; Lstock = 2 * Lh                            # square-cut at both ends, STOCK_EXTRA beyond the furthest point of each mitre
    blank_g = prism(np.array([-Lh, E[1], 0.0]), np.array([Lh, E[1], 0.0]), ey_b, ez_b)
else:
    xs = [np.dot(b, np.array([v.X, v.Y, v.Z]) - E) for v in knee_h.Vertexes]; Lstock = -min(xs) + STOCK_EXTRA
    blank_g = prism(np.array(E) - b * Lstock, np.array(E), ey_b, ez_b)
if PART == "seat": env_g = prism(np.array([-Lh, E[1], 0.0]), np.array([Lh, E[1], 0.0]), ey_b, ez_b, solid=True)
else: env_g = prism(np.array(E) - b * Lstock, np.array(E), ey_b, ez_b, solid=True)       # the full 40 x 40 bar the cavity of the channel is part of
STOCK_R = float(env("STOCK_R", 0.5))                                                    # real extrusion radius on the four web/flange corners (inside and outside); the knee model itself keeps sharp corners
if STOCK_R > 0:
    fe = []
    for e_ in blank_g.Edges:
        if e_.Curve.__class__.__name__ != "Line": continue
        d_ = e_.Vertexes[1].Point - e_.Vertexes[0].Point
        if abs(abs(np.dot(np.array([d_.x, d_.y, d_.z]) / d_.Length, b)) - 1) > 1e-6: continue
        pv = np.array([e_.Vertexes[0].Point.x, e_.Vertexes[0].Point.y, e_.Vertexes[0].Point.z]) - E
        u_, v_ = np.dot(pv, ey_b), np.dot(pv, ez_b)
        if abs(u_ - hb) < 1e-3 or abs(u_ - (hb - Tw)) < 1e-3: fe.append(e_)               # outer web corners (u=hb) and inner web corners (u=hb-Tw)
    print("stock corner edges filleted:", len(fe), "R", STOCK_R)
    blank_g = blank_g.makeFillet(STOCK_R, fe)
print("blank: %.1f mm long (mitre end +%.1f), final knee volume %.0f mm3, blank %.0f mm3" % (Lstock, STOCK_EXTRA, knee_ref.Volume, blank_g.Volume))
SL0, SL1 = -1.7, -1.3                                                                  # thin slab used to take the 2D section of the wall
slab = Part.makeBox(600, 600, SL1 - SL0, V(-400, -300, SL0))
SLD0, SLD1 = -(B - Tw / 2) - 0.2, -(B - Tw / 2) + 0.2; slabd = Part.makeBox(600, 600, SLD1 - SLD0, V(-400, -300, SLD0))     # same thin slab through the middle of the bottom flange
THRUD = B + 0.5                                                                         # floor of a bottom-flange cut, 0.5 mm below the underside
if PART == "knee":
    # printable sacrificial plug that fills the tube (supports the 3 mm walls against chatter / burrs / clamp crush; the cutter dips 0.5 mm into its top face)
    PLUG_L = Lstock - 4.0; PWD_ = B - Tw - 0.2; PHT_ = 2 * (hb - Tw) - 0.4                 # fills the U cavity: 36.8 wide (Y, across the open side), 33.6 tall (Z), 0.2 below the flange tips
    bx = Part.makeBox(PLUG_L, PWD_, PHT_, V(0, -PWD_ / 2, -PHT_ / 2))
    pl = bx.makeChamfer(0.8, [e for e in bx.Edges if abs(e.Vertexes[0].X - e.Vertexes[1].X) < 1e-6])
    pd = App.newDocument("plug_tmp"); po = pd.addObject("Part::Feature", "plug"); po.Shape = pl; Part.export([po], os.path.join(OUT, "plug_knee_tube.step")); App.closeDocument(pd.Name)
    stl(pl, os.path.join(OUT, "plug_knee_tube.stl"))
    print("plug: %.1f x %.1f x %.1f mm, %.0f cm3, valid %s; channel cavity %.1f deep x %.1f wide" % (pl.BoundBox.XLength, pl.BoundBox.YLength, pl.BoundBox.ZLength, pl.Volume / 1000, pl.isValid(), B - Tw, 2 * (hb - Tw)))
summary = []
res_all = {}
for side, mirror in ((("R", False), ("L", True)) if PART == "knee" else (("S", False),)):
    mir = (lambda s: s.mirror(V(0, 0, 0), V(0, 1, 0))) if mirror else (lambda s: s)         # machine-frame Y mirror gives the left knee
    blank0, final0 = mir(tr(blank_g, 0)), mir(tr(knee_ref, 0))
    remaining = blank0.copy(); setups = []; cur = blank0.copy(); blocked = []; pose_stocks = []; cur_f = mir(tr(env_g, 0))
    rolls = ROLLS if not mirror else [(-r) % 360 for r in ROLLS]                      # the mirrored (left) knee has its web on the other side: rolls run the other way
    for k, roll in enumerate(rolls):
        rot = lambda s, r=roll: tr_roll(s, r)
        def tr_roll(s, r):                                                              # roll a base-frame shape about the tube centreline
            a = math.radians(r); c, sn = math.cos(a), math.sin(a)
            m = App.Matrix(1, 0, 0, 0, 0, c, -sn, (-BB / 2) * (1 - c) * -1 * 0 + (BB / 2) * sn * 0, 0, sn, c, 0, 0, 0, 0, 1)
            sh = s.copy(); sh.rotate(V(0, 0, -BB / 2), V(1, 0, 0), r); return sh
        blank, final = rot(blank0), rot(final0)
        R = blank.cut(final)
        levels = [(SL1, slab, THRU, False)] + ([(SLD1, slabd, THRUD, True)] if LONG and roll % 180 == 0 else [])      # walls cut in this setup: the top wall, and with the long tool the bottom wall too
        helpers, cutters, thrus, faces_n = [], [], [], []
        mat = rot(cur); pose_stocks.append(rot(cur_f) if SIM_FILL else mat.copy())                                  # the running stock in this pose (earlier setups' cuts already taken out): this is the stock the simulator must see
        for s1, slb, thru, isdeep in levels:
            reg = R.common(slb); keep = final.common(slb)
            faces = []
            for sol in reg.Solids:
                tops = [f for f in sol.Faces if f.Surface.__class__.__name__ == "Plane" and abs(f.CenterOfMass.z - s1) < 1e-6 and abs(f.normalAt(0, 0).z - 1) < 1e-6]
                if not tops or tops[0].Area < 4.0: continue
                f = tops[0].copy(); f.translate(V(0, 0, -0.2)); f = Part.Face(f.Wires); f.fix(1e-6, 1e-6, 1e-6); g = f.makeOffset2D(GROW, 0, False, False, False)
                g = g.cut(keep).removeSplitter(); faces += [Part.Face(Part.Wire(x.OuterWire)) if not x.Wires[1:] else x for x in g.Faces if x.Area > 4.0]
            for f in faces:
                f = f.copy()
                if f.normalAt(0, 0).z < 0: f.reverse()
                if any(e.Curve.__class__.__name__ not in ("Line", "Circle") for e in f.Edges):      # ellipse / offset-curve edges upset the Pocket op: flatten the outline to a fine polyline
                    ps = f.OuterWire.discretize(Deflection=0.02); f = Part.Face(Part.makePolygon(ps + [ps[0]] if (ps[0] - ps[-1]).Length > 1e-6 else ps))
                z0 = f.BoundBox.ZMin
                h = f.copy(); sol = h.extrude(V(0, 0, -5.0)); sol.translate(V(0, 0, -thru - z0))      # top face at z = -thru
                top_h = Part.Face(sol.Faces[[j for j, ff in enumerate(sol.Faces) if abs(ff.CenterOfMass.z + thru) < 1e-6][0]])
                if isdeep:
                    col = f.copy(); col.translate(V(0, 0, -(B - Tw) + 0.1 - z0)); obst = Part.Face(col.Wires).extrude(V(0, 0, B)).common(mat).Volume       # material left above this bottom-flange region = the tool would have to cut through it
                    if obst > 5: blocked.append(obst)
                    print("   %s setup %d: bottom-flange region %.0f mm2, material above it %.1f mm3 %s" % (side, k + 1, f.Area, obst, "(BLOCKED)" if obst > 5 else "(clear)"))
                    cutters.append(top_h.extrude(V(0, 0, thru - (B - Tw) + 0.5)))
                else:
                    cutters.append(top_h.extrude(V(0, 0, thru + 2)))
                helpers.append(sol); thrus.append(thru)
            faces_n.append(faces)
            if not isdeep:
                for c_ in cutters: mat = mat.cut(c_)
        cur_r = rot(cur)
        for c_ in cutters: cur_r = cur_r.cut(c_)
        cur = cur_r.copy(); cur.rotate(V(0, 0, -BB / 2), V(1, 0, 0), -roll)
        cf_ = rot(cur_f)
        for c_ in cutters: cf_ = cf_.cut(c_)
        cur_f = cf_.copy(); cur_f.rotate(V(0, 0, -BB / 2), V(1, 0, 0), -roll)
        faces = [f for fs in faces_n for f in fs]
        setups.append((roll, blank, final, helpers, cutters, thrus))
        print("  %s setup %d (roll %d deg, %s): %d region(s), areas %s" % (side, k + 1, roll, ROLL_NAMES[ROLLS[k]], len(faces), ", ".join("%.0f" % f.Area for f in faces)))
    if LONG and blocked:
        print("%s: LONG=1 NOT POSSIBLE: %d bottom-flange region(s) have material above them (%s mm3) that the tool would have to cut through; use the 3-setup program (no LONG) for this part" % (side, len(blocked), ", ".join("%.0f" % v for v in blocked))); continue
    # whole-sequence check: apply the 4 setups' vertical cuts to the base blank and compare with the reference knee
    run = blank0.copy()
    for roll, blank, final, helpers, cutters, thrus in setups:
        inv = run.copy(); inv.rotate(V(0, 0, -BB / 2), V(1, 0, 0), roll)
        for sol in cutters: inv = inv.cut(sol)
        inv.rotate(V(0, 0, -BB / 2), V(1, 0, 0), -roll); run = inv
    over = final0.cut(run).Volume; under = run.cut(final0).Volume
    print("%s: after all setups vs reference knee: material left over %.0f mm3, over-cut %.0f mm3 (reference removal %.0f mm3)" % (side, under, over, blank0.cut(final0).Volume))
    # ONE Job PER SETUP, all in one document per part: FreeCAD's simulator and stock handling see ONE stock per Job, and every roll presents a different pose of the (already partly cut) channel,
    # so each setup gets its own Job with its own stock = the channel in that pose after the earlier setups. (A single Job with work planes parallel to the table cannot roll its stock.)
    # The posted programs of the Jobs are joined into one file per part with an M0 pause between them.
    doc = App.newDocument("Knee%s" % side if PART == "knee" else "SeatTube")
    try:                                                                                  # FreeCAD 26.x machine library; 1.1.x has no Machine module
        from Machine.models.machine import Machine, MachineFactory
        MachineFactory.set_config_directory(os.path.join(OUT, "machines"))                # machine file lives in the repo; copy it to your CAM machine library to use it in the GUI
        mach = Machine.create_3axis_config(); mach.name = MACHINE; mach.postprocessor_file_name = "linuxcnc"; MachineFactory.save_configuration(mach)
    except ImportError: print("no Machine module in this FreeCAD, skipping the machine file")
    jobs = []
    for k, (roll, blank, final, helpers, cutters, thrus) in enumerate(setups):
        mb = doc.addObject("Part::Feature", "Blank_%s_S%d" % (side, k + 1)); mb.Shape = turn90(pose_stocks[k]) if ROT == 90 else pose_stocks[k]; mb.Label = "Stock in setup %d (roll %d deg, earlier setups cut%s)" % (k + 1, roll, ", cavity filled by the plug" if SIM_FILL else "")
        mf = doc.addObject("Part::Feature", "Final_%s_S%d" % (side, k + 1)); mf.Shape = turn90(final) if ROT == 90 else final; mf.Label = "Finished part, setup %d pose" % (k + 1)
        hobjs = []
        for j, h in enumerate(helpers):
            ho = doc.addObject("Part::Feature", "Region_%s_S%d_%d" % (side, k + 1, j + 1)); ho.Shape = turn90(h) if ROT == 90 else h; ho.Label = "Region_S%d_%d" % (k + 1, j + 1); hobjs.append(ho)
        job = PJ.Create("Job_%s_S%d" % (side, k + 1), [mb, mf] + hobjs)
        job.Label = "%s setup %d: roll %d deg, %s" % ("Knee %s" % side if PART == "knee" else "Seat tube", k + 1, roll, ROLL_NAMES[roll])
        try: job.Machine = MACHINE
        except Exception: pass
        tc = job.Tools.Group[0]; tc.Label = "T1 %gmm carbide %d-flute endmill" % (TOOL_D, FLUTES); tc.ToolNumber = 1
        tc.Tool.Diameter = "%g mm" % TOOL_D; tc.Tool.Flutes = FLUTES
        tc.SpindleSpeed = SPINDLE; tc.HorizFeed = "%g mm/min" % FEED; tc.VertFeed = "%g mm/min" % PLUNGE; tc.HorizRapid = "3000 mm/min"; tc.VertRapid = "1500 mm/min"
        old = job.Stock
        st = doc.addObject("Part::Feature", "Stock_%s_S%d" % (side, k + 1)); st.Shape = turn90(pose_stocks[k]) if ROT == 90 else pose_stocks[k].copy(); st.Label = "Stock: 40x40x3 C-channel%s in setup %d pose" % (" + plug" if SIM_FILL else "", k + 1); job.Stock = st      # the real channel, in this setup's pose
        try: st.ViewObject.Transparency = 60
        except Exception: pass
        try: doc.removeObject(old.Name)
        except Exception: pass
        doc.recompute()
        clones = {c.Label.replace('Model-', '', 1): c for c in job.Model.Group}
        for j, thru in enumerate(thrus):
            cl = clones["Region_S%d_%d" % (k + 1, j + 1)]
            topf = [n + 1 for n, ff in enumerate(cl.Shape.Faces) if abs(ff.CenterOfMass.z + thru) < 1e-6 and ff.Surface.__class__.__name__ == "Plane"][0]
            tf_ = cl.Shape.Faces[topf - 1]
            try: slot_ok = CUT_MODE == "contour" and tf_.Area >= SLOT_MIN and tf_.makeOffset2D(-TOOL_D / 2 - 0.01).Area > 1.0      # the tool fits inside the region: cut only its outline (a slot round the offcut), not all of its area
            except Exception: slot_ok = False
            bot = thru > THRU + 1
            if slot_ok:
                op = PF.Create("Slot_%s_S%d_%d" % (side, k + 1, j + 1), parentJob=job); op.Label = "Setup %d %sslot %d" % (k + 1, "bottom " if bot else "", j + 1)
                op.Base = [(cl, ["Face%d" % topf])]; op.ToolController = tc
                op.setExpression('StepDown', None); op.StepDown = STEP; op.Side = "Inside"; op.Direction = "CW"; op.UseComp = True; op.processPerimeter = True; op.processHoles = False; op.processCircles = False
            else:
                op = PK.Create("Pocket_%s_S%d_%d" % (side, k + 1, j + 1), parentJob=job); op.Label = "Setup %d %spocket %d" % (k + 1, "bottom " if bot else "", j + 1)
                op.Base = [(cl, ["Face%d" % topf])]; op.ToolController = tc
                op.setExpression('StepDown', None); op.StepDown = STEP; op.CutMode = "Climb"; op.ClearingPattern = "Offset"; op.StepOver = STEPOVER; op.ExtraOffset = 0
            if bot: op.setExpression('StartDepth', None); op.StartDepth = -(B - Tw) + 0.5; op.setExpression('FinalDepth', None); op.FinalDepth = -thru        # bottom-flange cut: start just above the flange, end 0.5 mm below it
        doc.recompute()
        for op in job.Operations.Group:                                                      # a few regions upset the Offset clearing; fall back to other patterns
            for pat in ("ZigZag", "Line", "Spiral"):
                if not hasattr(op, "ClearingPattern") or (op.Path and len(op.Path.Commands) > 0): break
                op.ClearingPattern = pat; doc.recompute(); print("   %s: Offset failed, trying %s -> %d commands" % (op.Name, pat, len(op.Path.Commands) if op.Path else 0))
        ncmd = [len(o.Path.Commands) if o.Path else 0 for o in job.Operations.Group]
        print("  %s setup %d: stock %.0f mm3 in this pose, %d op(s), path commands %s" % (side, k + 1, st.Shape.Volume, len(ncmd), ncmd))
        jobs.append(job)
    doc.saveAs(os.path.join(OUT, "%s.FCStd" % FNAME(side)))
    try:
        parts_ = []
        for job in jobs:
            pp_ = PP.PostProcessorFactory.get_post_processor(job, "linuxcnc"); r = pp_.export2() if hasattr(pp_, "export2") else pp_.export()      # 26.x: export2, 1.1.x: export
            parts_.append("".join(g for (_, g) in r).split("\n") if r else [])
        def tail_start(ls): return max(i for i, l in enumerate(ls) if l.strip() in ("M05", "M5"))                  # start of the postamble (spindle off, reset, end)
        out_l = parts_[0][:tail_start(parts_[0])]; first_job_lines = len(out_l)
        for n_, ls in enumerate(parts_[1:], 2):                                                                    # later setups: pause, then everything from the first operation to its postamble
            s_ = [i for i, l in enumerate(ls) if re.match(r"\(Setup %d " % n_, l.strip())][0]
            out_l += ["M5", "G0 Z50.000", "(MSG, Setup %d: roll part - %s -, re-clamp, re-touch-off G54 X0 Y0 Z0)" % (n_, ROLL_NAMES[ROLLS[n_ - 1]]), "M0", "M3 S%d" % SPINDLE] + ls[s_:tail_start(ls)]
        out_l += parts_[0][tail_start(parts_[0]):]
        seen_b = False; fin = []
        for ln in out_l:                                                                                           # long tool: the offcuts of the top wall must come out before the bottom-flange cuts
            m2_ = re.match(r"\(Setup (\d+) bottom ", ln.strip())
            if m2_ and not seen_b:
                seen_b = True; fin += ["M5", "G0 Z50.000", "(MSG, Setup %s: take out the loose top-flange offcuts, the long tool goes down through where they were; check the tool reach)" % m2_.group(1), "M0", "M3 S%d" % SPINDLE]
            fin.append(ln)
        if ROT == 90: fin = [l.replace("(front, +Y side)", "(+X side)") for l in fin]
        if NO_TC: fin = [l for l in fin if l.strip() not in ("M6 T1", "G43 H1")]
        if MIST:
            f2 = []
            for l in fin:
                if re.match(r"M0?5\b", l.strip()): f2.append("M9")
                f2.append(l)
                if re.match(r"M3 S", l.strip()): f2.append("M7")
            fin = f2
        if ROT == 90: fin = ["(Rotated 90 deg for a vice with its jaws along X: channel along +Y from the faced end; G54 X0 = %s, Y0 = faced end face, Z0 = top of the wall being cut)" % ("channel centreline" if XSHIFT == 0 else "the bar edge, the channel spans X %g..%g" % (XSHIFT - 20, XSHIFT + 20))] + fin
        fin = [re.sub(r"\s+G64(\s+P[0-9.]+)?\s*$", "", l) for l in fin]                                          # grblHAL rejects G64 (error:20); it blends moves anyway
        fin = [(l[:66].rstrip() + ")") if (l.startswith("(") and len(l) > 70) else l for l in fin]                   # grblHAL: max ~80 chars a line (error:11); the post writes long comments
        gcode = "\n".join(fin); open(os.path.join(OUT, "%s.ngc" % FNAME(side)), "w").write(gcode); print("   gcode lines", gcode.count("\n"))
    except Exception as e: print("   post failed:", type(e).__name__, str(e)[:160])
    App.closeDocument(doc.Name)
