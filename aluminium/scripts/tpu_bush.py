# TPU mushroom bush (one half; print 4 per bracket, 2 per end cylinder). Geometry follows the aftermarket Nissan transmission-crossmember bush in
# leehambley/S30-Chassis-Bushings (14-1601-BL): head OD 38.8 with a rounded outer edge, bore for the OD 16 steel sleeve, sleeve 58.6 long.
# Library used by build_box_bracket.py (render stand-ins) and build_tpu_bush.py (writes tpu_bush/tpu_bush_half.step/.stl).
import os, math, struct
import FreeCAD as App, Part
V = App.Vector
env = os.environ.get
SLEEVE_L = float(env("SLEEVE_L", 58.6))            # steel sleeve length = assumed plate gap (from the bush model: 42 cylinder + 2 x 7.6 heads + ~1.4)
HEAD_OD = float(env("HEAD_OD", 38.8))
INTERF = float(env("TPU_INTERF", 0.4))             # shank oversize over the tube bore (press fit in TPU)
SLEEVE_FIT = float(env("TPU_SLEEVE_FIT", 0.15))    # bore undersize against the sleeve OD
SHANK_GAP = float(env("TPU_SHANK_GAP", 0.25))      # each shank stops this short of the middle, so the two halves never bind
def half(LEN, BUSH_BORE=29.0, SLEEVE_OD=16.0):
    H = (SLEEVE_L - LEN) / 2.0; S = LEN / 2.0 - SHANK_GAP; rs = (BUSH_BORE + INTERF) / 2.0; rb = (SLEEVE_OD - SLEEVE_FIT) / 2.0
    sh = Part.makeCylinder(HEAD_OD / 2, H, V(0, 0, 0), V(0, 0, 1)).fuse(Part.makeCylinder(rs, S, V(0, 0, H), V(0, 0, 1)))
    try:                                           # rounded outer edge of the head (like the original) and a lead-in chamfer on the shank tip
        e1 = [e for e in sh.Edges if abs(e.BoundBox.ZMin) < 1e-6 and abs(e.BoundBox.ZMax) < 1e-6 and abs(e.BoundBox.XLength - HEAD_OD) < 1e-3]
        sh = sh.makeFillet(min(2.0, H - 0.5), e1)
        e2 = [e for e in sh.Edges if abs(e.BoundBox.ZMin - (H + S)) < 1e-6 and abs(e.BoundBox.ZMax - (H + S)) < 1e-6 and abs(e.BoundBox.XLength - 2 * rs) < 1e-3]
        sh = sh.makeChamfer(1.0, e2)
    except Exception as ex: print("tpu_bush: fillet/chamfer skipped:", ex)
    sh = sh.cut(Part.makeCylinder(rb, H + S + 2, V(0, 0, -1), V(0, 0, 1))).removeSplitter()
    return sh, H, S
def place(sh, H, LEN, sg, YC, XC, ZC, back):
    s = sh.copy()
    if not back: s.Placement = App.Placement(V(sg * XC, YC - LEN / 2 - H, ZC), App.Rotation(V(1, 0, 0), -90))
    else: s.Placement = App.Placement(V(sg * XC, YC + LEN / 2 + H, ZC), App.Rotation(V(1, 0, 0), 90))
    return s
