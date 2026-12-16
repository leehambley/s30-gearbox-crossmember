# writes tpu_bush/tpu_bush_half.step/.stl (one half; print 4 per bracket): freecadcmd scripts/build_tpu_bush.py
import os, struct, sys
import FreeCAD as App, Part
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tpu_bush
from tpu_bush import half, HEAD_OD, INTERF, SLEEVE_FIT, SLEEVE_L
env = os.environ.get
LEN = float(env("CYL_LEN", 41.0)); BB = float(env("BUSH_BORE", 29.0)); SO = float(env("SLEEVE_OD", 16.0))
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tpu_bush"); os.makedirs(R, exist_ok=True)
sh, H, S = half(LEN, BB, SO)
t = App.newDocument("t"); o = t.addObject("Part::Feature", "tpu_bush_half"); o.Shape = sh; Part.export([o], os.path.join(R, "tpu_bush_half.step"))
vs, fs = sh.tessellate(0.05)
with open(os.path.join(R, "tpu_bush_half.stl"), "wb") as fh:
    fh.write(b"tpu bush half".ljust(80, b" ")); fh.write(struct.pack("<I", len(fs)))
    for a_, b_, c_ in fs:
        nn = (vs[b_] - vs[a_]).cross(vs[c_] - vs[a_])
        if nn.Length > 0: nn.normalize()
        fh.write(struct.pack("<12fH", nn.x, nn.y, nn.z, *vs[a_], *vs[b_], *vs[c_], 0))
bb = sh.BoundBox
print("TPU bush half: head OD %.1f x %.2f, shank OD %.2f x %.2f, bore %.2f, total %.2f long, valid %s, volume %.0f mm3 (print head down, 4 off)" % (HEAD_OD, H, BB + INTERF, S, SO - SLEEVE_FIT, bb.ZLength, sh.isValid(), sh.Volume))
print("stack per end: 2 x %.2f head + 2 x %.2f shank = %.2f vs sleeve %.1f (cylinder %.1f)" % (H, S, 2 * H + 2 * S, SLEEVE_L, LEN))
