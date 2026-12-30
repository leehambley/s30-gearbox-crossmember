# FreeCAD CAM (Path): "setup 0" for the knee tubes, face the square (E) end of OVERSIZED stock down to length before the knee setups.
# The bar is held in the vice with its length along Y, hanging out of the front; the end face is cut by side milling along X, in several Z stepdowns (the cutter is shorter than the 40 mm face).
#   G54: X0 = one side of the 40 mm section, Y0 = the FINISHED end face (the stock to remove lies at Y < 0), Z0 = top of the bar. The vice holds the bar at Y > 0.
# Run: freecadcmd scripts/build_knee_face.py
#   env: STOCK_LEN (measured stock length, default 88.97), FINAL_LEN (blank length the knee programs expect, default 86.7), BAR_W / BAR_H (section, default 40 x 40)
#        TOOL_D, FLUTES, SPINDLE, FEED, PLUNGE, STEPOVER, FACE_STEPS (Z stepdowns, default 3)
# Output: cam/knee_face_end.FCStd and cam/knee_face_end.ngc (the same facing serves both knees; the end is square)
import FreeCAD as App, Part, os, sys
from FreeCAD import Vector as V
sys.stdout.reconfigure(line_buffering=True)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "cam"); os.makedirs(OUT, exist_ok=True)
env = os.environ.get
STOCK_LEN = float(env("STOCK_LEN", 88.97)); FINAL_LEN = float(env("FINAL_LEN", 86.7)); W = float(env("BAR_W", 40)); H = float(env("BAR_H", 40))
TOOL_D = float(env("TOOL_D", 6)); FLUTES = int(env("FLUTES", 2)); SPINDLE = int(env("SPINDLE", 8000)); FEED = float(env("FEED", 800)); PLUNGE = float(env("PLUNGE", 250)); STEPOVER = int(env("STEPOVER", 35))
STEPS = int(env("FACE_STEPS", 3)); STEP = H / STEPS; MACHINE = env("MACHINE", "VMC 3-axis")
EXTRA = STOCK_LEN - FINAL_LEN
if EXTRA <= 0.05: sys.exit("STOCK_LEN %.2f is not longer than FINAL_LEN %.2f: nothing to face" % (STOCK_LEN, FINAL_LEN))
if EXTRA > TOOL_D / 2: sys.exit("%.2f mm to remove is more than half the tool diameter in one radial pass: split it" % EXTRA)
import Path.Main.Job as PJ, Path.Op.Pocket as PK, Path.Post.Processor as PP
print("facing %.2f mm off the end (stock %.2f -> %.2f), %d Z steps of %.2f mm" % (EXTRA, STOCK_LEN, FINAL_LEN, STEPS, STEP))
stock = Part.makeBox(W, STOCK_LEN, H, V(0, -EXTRA, -H))                                     # the bar (cavity of the channel filled by the plug, as in the knee jobs)
final = Part.makeBox(W, FINAL_LEN, H, V(0, 0, -H))                                           # the bar at length
OVER = 2 * TOOL_D                                                                            # region reaches 2 tool diameters beyond each side of the bar, so the cutter starts and ends clear of it
rx0, rx1, ry0, ry1 = -OVER, W + OVER, -(EXTRA + TOOL_D + 1.0), 0.0                           # plan region: Y1 = finished face, so the first (outer) ring puts the tool edge exactly on it
poly = Part.makePolygon([V(rx0, ry0, 0), V(rx1, ry0, 0), V(rx1, ry1, 0), V(rx0, ry1, 0), V(rx0, ry0, 0)])
fc = Part.Face(poly); fc.translate(V(0, 0, -H)); region = fc.extrude(V(0, 0, -5.0))          # floor of the cut = bottom of the bar
doc = App.newDocument("KneeFaceEnd")
try:                                                                                         # FreeCAD 26.x machine library; 1.1.x has no Machine module, the Job then just carries the label
    from Machine.models.machine import Machine, MachineFactory
    MachineFactory.set_config_directory(os.path.join(OUT, "machines"))
    mach = Machine.create_3axis_config(); mach.name = MACHINE; mach.postprocessor_file_name = "linuxcnc"; MachineFactory.save_configuration(mach)
except ImportError: print("no Machine module in this FreeCAD, skipping the machine file")
mb = doc.addObject("Part::Feature", "Blank_Face"); mb.Shape = stock; mb.Label = "Oversized stock %.2f long (%.2f to face off the end)" % (STOCK_LEN, EXTRA)
mf = doc.addObject("Part::Feature", "Final_Face"); mf.Shape = final; mf.Label = "Bar at length %.2f" % FINAL_LEN
ho = doc.addObject("Part::Feature", "Region_Face_1"); ho.Shape = region; ho.Label = "Region_Face_1"
job = PJ.Create("Job_Face_End", [mb, mf, ho]); job.Label = "Setup 0: face the square end to length (bar along Y, cut along X)"
try: job.Machine = MACHINE
except Exception: pass
tc = job.Tools.Group[0]; tc.Label = "T1 %gmm carbide %d-flute endmill" % (TOOL_D, FLUTES); tc.ToolNumber = 1
tc.Tool.Diameter = "%g mm" % TOOL_D; tc.Tool.Flutes = FLUTES
tc.SpindleSpeed = SPINDLE; tc.HorizFeed = "%g mm/min" % FEED; tc.VertFeed = "%g mm/min" % PLUNGE; tc.HorizRapid = "3000 mm/min"; tc.VertRapid = "1500 mm/min"
old = job.Stock
st = doc.addObject("Part::Feature", "Stock_Face"); st.Shape = stock.copy(); st.Label = "Stock: %gx%g bar, %.2f long" % (W, H, STOCK_LEN); job.Stock = st
try: st.ViewObject.Transparency = 60
except Exception: pass
try: doc.removeObject(old.Name)
except Exception: pass
doc.recompute()
clones = {c.Label.replace("Model-", "", 1): c for c in job.Model.Group}
cl = clones["Region_Face_1"]
topf = [n + 1 for n, ff in enumerate(cl.Shape.Faces) if abs(ff.CenterOfMass.z + H) < 1e-6 and ff.Surface.__class__.__name__ == "Plane"][0]
op = PK.Create("Face_End", parentJob=job); op.Label = "Setup 0 face end to length"
op.Base = [(cl, ["Face%d" % topf])]; op.ToolController = tc
op.setExpression("StepDown", None); op.StepDown = STEP; op.CutMode = env("FACE_CUT_MODE", "Conventional"); op.ClearingPattern = "Offset"; op.StepOver = STEPOVER; op.ExtraOffset = 0
doc.recompute()
for pat in ("ZigZag", "Line", "Spiral"):
    if op.Path and len(op.Path.Commands) > 0: break
    op.ClearingPattern = pat; doc.recompute(); print("Offset failed, trying %s -> %d commands" % (pat, len(op.Path.Commands) if op.Path else 0))
print("path commands:", len(op.Path.Commands) if op.Path else 0)
doc.saveAs(os.path.join(OUT, "knee_face_end.FCStd"))
pp_ = PP.PostProcessorFactory.get_post_processor(job, "linuxcnc"); r = pp_.export2() if hasattr(pp_, "export2") else pp_.export()      # 26.x: export2, 1.1.x: export
gcode = "".join(g for (_, g) in r) if r else ""
open(os.path.join(OUT, "knee_face_end.ngc"), "w").write(gcode); print("gcode lines", gcode.count("\n"))
App.closeDocument(doc.Name)
